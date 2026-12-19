"""REST cho D8. Mỗi yêu cầu dùng một adapter, không giữ khóa hay prompt trong thống kê."""

import re
from time import monotonic
from typing import Protocol

import httpx
from ung_dung.cau_hinh.cai_dat import lay_cau_hinh
from ung_dung.tao_cau_tra_loi.bo_kiem_soat_han_muc import lay_bo_kiem_soat_han_muc

BASES = {
    "gemini": "https://generativelanguage.googleapis.com/v1beta",
    "groq": "https://api.groq.com/openai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "ollama": "http://localhost:11434/v1",
}
FREE = {
    "gemini": ("gemini-3.8-flash", "gemini-3.5-flash-lite"),
    "groq": ("openai/gpt-oss-20b", "openai/gpt-oss-120b"),
    "openrouter": ("openrouter/free",),
    "ollama": ("qwen2.5:7b",),
}


class D8AiProvider(Protocol):
    ten_nha_cung_cap: str
    model_hien_tai: str
    la_dich_vu_ngoai: bool
    chi_free_tier: bool

    def generate(self, prompt: str, timeout: float) -> str: ...


class AiError(Exception):
    def __init__(self, message, status=502):
        super().__init__(message)
        self.status = status


def valid_key(value):
    return bool(
        value
        and value.isascii()
        and value.isprintable()
        and not re.search(
            r"\s|tam_thoi|dien_api|placeholder|your[_-]|chua_co|change[_-]?me|^x+$|^<",
            value,
            re.I,
        )
    )


def allowed(name, model):
    if model in FREE[name]:
        return True
    if name == "openrouter":
        return bool(re.fullmatch(r"[\w.-]+/[\w.-]+:free", model, re.ASCII))
    if name == "ollama":
        return (
            bool(re.fullmatch(r"[\w.-]+(:[\w.-]+)?", model, re.ASCII))
            and "cloud" not in model.lower()
        )
    return False


def settings():
    cfg = lay_cau_hinh()
    name = cfg.D8_AI_NHA_CUNG_CAP.lower().strip()
    base = cfg.D8_AI_BASE_URL.strip().rstrip("/")
    compatible = name == "openai_compatible"
    if compatible:
        # Một endpoint tùy ý không chứng minh được model miễn phí hoặc tính cục bộ.
        name = next(
            (n for n in ("groq", "openrouter") if BASES[n] == base),
            "ollama" if base.startswith("http://") else "",
        )
    if name not in BASES:
        raise AiError("Nhà cung cấp hoặc URL chưa được hỗ trợ.", 503)
    if name == "ollama":
        base = base or cfg.OLLAMA_BASE_URL.rstrip("/")
        if not base.endswith("/v1"):
            base += "/v1"
        if not re.fullmatch(
            r"http://(?:localhost|127\.0\.0\.1|\[::1\]):[0-9]{1,5}/v1", base
        ):
            raise AiError("Ollama phải chạy trên máy cục bộ.", 503)
        base = base.replace("localhost", "127.0.0.1")
        key = ""
    else:
        base = base or BASES[name]
        if base != BASES[name]:
            raise AiError("URL không thuộc nhà cung cấp đã chọn.", 503)
        key = getattr(
            cfg, ("OPENAI" if compatible else name.upper()) + "_API_KEY"
        ).strip()
    model = cfg.D8_AI_MODEL.strip() or FREE[name][0]
    backup = cfg.D8_AI_MODEL_DU_PHONG.strip()
    error = ""
    if not allowed(name, model) or (backup and not allowed(name, backup)):
        error = "Model không thuộc danh sách miễn phí."
    elif name != "ollama" and not valid_key(key):
        error = "Thiếu API key hoặc key là giá trị mẫu."
    return (
        dict(
            nha_cung_cap=name,
            model=model if allowed(name, model) else "",
            model_du_phong=backup if backup != model and allowed(name, backup) else "",
            la_dich_vu_ngoai=name != "ollama",
            chi_free_tier=cfg.D8_AI_CHI_GOI_FREE_TIER,
            da_co_key=valid_key(key),
            ghi_chu_ai=error,
        ),
        base,
        key,
    )


def status():
    try:
        info, _, _ = settings()
    except AiError as exc:
        info = dict(
            nha_cung_cap="",
            model="",
            model_du_phong="",
            la_dich_vu_ngoai=True,
            chi_free_tier=True,
            da_co_key=False,
            ghi_chu_ai=str(exc),
        )
    quota = None
    if info["nha_cung_cap"] == "gemini":
        limiter = lay_bo_kiem_soat_han_muc()
        stats = limiter.lay_thong_ke()
        quota = {
            k: stats[k]
            for k in (
                "trang_thai",
                "rpm_hien_tai",
                "rpm_toi_da",
                "rpd_hien_tai",
                "rpd_toi_da",
            )
        }
        quota["tpm_toi_da"] = limiter.tpm_toi_da
    ready = not info["ghi_chu_ai"] and (not quota or quota["trang_thai"] == "HOAT_DONG")
    return dict(info, san_sang=ready, han_muc=quota)


def provider() -> D8AiProvider:
    info, base, key = settings()
    if info["ghi_chu_ai"]:
        raise AiError(info["ghi_chu_ai"], 503)
    cls = (
        GeminiRestFreeAdapter
        if info["nha_cung_cap"] == "gemini"
        else OpenAiCompatibleAdapter
    )
    return cls(info, base, key)


class RestAdapter:
    def __init__(self, info, base, key):
        self.ten_nha_cung_cap = info["nha_cung_cap"]
        self.la_dich_vu_ngoai = info["la_dich_vu_ngoai"]
        self.chi_free_tier = info["chi_free_tier"]
        self.model_hien_tai = info["model"]
        self.backup = info["model_du_phong"]
        self.base = base
        self._key = key

    def generate(self, prompt, timeout):
        deadline = monotonic() + timeout
        limiter = (
            lay_bo_kiem_soat_han_muc() if self.ten_nha_cung_cap == "gemini" else None
        )
        tokens = len(prompt.encode("utf8")) + 8192
        limited = False
        try:
            with httpx.Client(trust_env=False, follow_redirects=False) as client:
                for model in (self.model_hien_tai, self.backup):
                    if not model:
                        break
                    if limiter and not limiter.kiem_tra_han_muc(model, tokens)[0]:
                        raise AiError("Đã chạm hạn mức hoặc đang tạm dừng Gemini.", 429)
                    remaining = deadline - monotonic()
                    if remaining <= 0:
                        raise httpx.TimeoutException("timeout")
                    response = self.send(client, model, prompt, remaining)
                    if response.status_code == 429:
                        limited = True
                        continue
                    response.raise_for_status()
                    result = self.extract(response.json())
                    if not isinstance(result, str) or len(result) > 64000:
                        raise ValueError
                    self.model_hien_tai = model
                    return result
            raise AiError("Nhà cung cấp đang giới hạn yêu cầu (429).", 429)
        except httpx.TimeoutException:
            raise AiError("Quá thời gian chờ AI.", 504) from None
        except (
            httpx.HTTPError,
            httpx.InvalidURL,
            ValueError,
            KeyError,
            TypeError,
            IndexError,
            RecursionError,
        ):
            raise AiError("Lỗi kết nối hoặc phản hồi AI không hợp lệ.") from None
        finally:
            # Chỉ cho phép một lần dự phòng trong cùng ngân sách, rồi ngắt toàn cụm.
            if limited and limiter:
                limiter.ghi_nhan_loi_429()


class GeminiRestFreeAdapter(RestAdapter):
    def send(self, client, model, prompt, timeout):
        return client.post(
            f"{self.base}/models/{model}:generateContent",
            headers={"x-goog-api-key": self._key},
            timeout=timeout,
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "responseMimeType": "application/json",
                    "maxOutputTokens": 8192,
                },
            },
        )

    def extract(self, data):
        return data["candidates"][0]["content"]["parts"][0]["text"]


class OpenAiCompatibleAdapter(RestAdapter):
    def send(self, client, model, prompt, timeout):
        return client.post(
            self.base + "/chat/completions",
            headers={"Authorization": "Bearer " + self._key} if self._key else {},
            timeout=timeout,
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "response_format": {"type": "json_object"},
                "max_tokens": 8192,
            },
        )

    def extract(self, data):
        return data["choices"][0]["message"]["content"]

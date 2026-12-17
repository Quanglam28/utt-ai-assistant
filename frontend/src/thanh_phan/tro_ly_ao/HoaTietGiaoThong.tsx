import React from 'react';

/**
 * Họa tiết giao thông nghệ thuật ở đáy Chatbox:
 * Tàu cao tốc hiện đại, cầu dây văng, đường cao tốc uốn lượn và đường chân trời thành phố.
 * Thiết kế bằng vector SVG thuần sắc nét trên mọi mật độ điểm ảnh (Retina / 4K).
 */
export const HoaTietGiaoThong: React.FC<{ className?: string }> = ({ className = 'w-full h-auto' }) => {
  return (
    <div className={`relative overflow-hidden select-none pointer-events-none ${className}`}>
      <svg
        viewBox="0 0 440 120"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="w-full h-auto drop-shadow-sm"
      >
        <defs>
          <linearGradient id="dai_cam_dam" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#EA580C" stopOpacity="0.85" />
            <stop offset="50%" stopColor="#F97316" stopOpacity="0.75" />
            <stop offset="100%" stopColor="#FB923C" stopOpacity="0.85" />
          </linearGradient>

          <linearGradient id="dai_cam_nhe" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#FDBA74" stopOpacity="0.4" />
            <stop offset="60%" stopColor="#FED7AA" stopOpacity="0.3" />
            <stop offset="100%" stopColor="#F97316" stopOpacity="0.4" />
          </linearGradient>

          <linearGradient id="vang_kem" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stopColor="#FFF7ED" stopOpacity="0" />
            <stop offset="100%" stopColor="#FFEDD5" stopOpacity="0.6" />
          </linearGradient>
        </defs>

        {/* Nền hoàng hôn ấm áp */}
        <rect x="0" y="30" width="440" height="90" fill="url(#vang_kem)" />

        {/* Đường chân trời thành phố (City Skyline Silhouette) ở giữa */}
        <g fill="#E28E58" opacity="0.45">
          <rect x="155" y="45" width="10" height="40" rx="1" />
          <rect x="168" y="38" width="14" height="47" rx="1" />
          <polygon points="175,28 171,38 179,38" />
          <rect x="185" y="50" width="8" height="35" rx="1" />
          <rect x="196" y="42" width="16" height="43" rx="1" />
          <rect x="215" y="32" width="12" height="53" rx="1" />
          <polygon points="221,20 218,32 224,32" />
          <rect x="230" y="48" width="9" height="37" rx="1" />
          <rect x="242" y="39" width="13" height="46" rx="1" />
        </g>

        {/* Cầu dây văng bên phải */}
        <g stroke="#E07A3B" strokeWidth="1.2" opacity="0.65">
          {/* Trụ tháp cầu */}
          <polygon points="320,15 323,80 317,80" fill="#E07A3B" opacity="0.8" />
          {/* Các sợi cáp văng */}
          <line x1="320" y1="20" x2="270" y2="78" />
          <line x1="320" y1="28" x2="282" y2="78" />
          <line x1="320" y1="36" x2="295" y2="78" />
          <line x1="320" y1="44" x2="307" y2="78" />

          <line x1="320" y1="20" x2="370" y2="78" />
          <line x1="320" y1="28" x2="358" y2="78" />
          <line x1="320" y1="36" x2="345" y2="78" />
          <line x1="320" y1="44" x2="333" y2="78" />
          {/* Bản dầm cầu */}
          <line x1="265" y1="78" x2="380" y2="78" strokeWidth="2.5" />
        </g>

        {/* Tàu cao tốc đường sắt hiện đại (Bullet Train) bên trái */}
        <g transform="translate(32, 42)">
          {/* Thân tàu */}
          <path
            d="M0,42 Q20,38 45,34 L125,28 Q135,27 140,32 L138,48 Q130,52 110,53 L35,53 Q10,53 0,42 Z"
            fill="#FFFFFF"
            stroke="#D97706"
            strokeWidth="1.3"
          />
          {/* Mũi khí động học và kính lái */}
          <path
            d="M5,42 Q22,39 42,36 L48,43 L15,46 Z"
            fill="#D97706"
            opacity="0.85"
          />
          {/* Cửa sổ thân tàu */}
          <g fill="#D97706" opacity="0.75">
            <rect x="52" y="36" width="10" height="6" rx="1.5" />
            <rect x="65" y="35" width="10" height="6" rx="1.5" />
            <rect x="78" y="34" width="10" height="6" rx="1.5" />
            <rect x="91" y="33" width="10" height="6" rx="1.5" />
            <rect x="104" y="32" width="10" height="6" rx="1.5" />
            <rect x="117" y="31" width="10" height="6" rx="1.5" />
          </g>
          {/* Dải phản quang màu cam dưới thân tàu */}
          <path d="M12,48 L136,44" stroke="#EA580C" strokeWidth="2" strokeLinecap="round" />
          {/* Bánh xe & ray */}
          <line x1="0" y1="55" x2="145" y2="55" stroke="#F59E0B" strokeWidth="1.5" strokeDasharray="3 2" />
        </g>

        {/* Các dải đường cao tốc uốn lượn màu cam (Curved Highway Waves) */}
        <path
          d="M0,90 Q120,68 250,85 T440,75 L440,120 L0,120 Z"
          fill="url(#dai_cam_nhe)"
        />
        <path
          d="M0,100 Q150,75 280,95 T440,85 L440,120 L0,120 Z"
          fill="url(#dai_cam_dam)"
        />

        {/* Vạch kẻ đường cao tốc */}
        <path
          d="M0,105 Q140,82 270,98 T440,90"
          stroke="#FFFFFF"
          strokeWidth="1.2"
          strokeDasharray="8 6"
          opacity="0.75"
        />
      </svg>
    </div>
  );
};

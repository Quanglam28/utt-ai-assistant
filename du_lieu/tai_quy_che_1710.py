import urllib.request
import re
import ssl
import os

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

url = 'https://utt.edu.vn/vn/daotao/quy-dinh-quy-che/quy-che-dao-tao-trinh-do-dai-hoc-a15936.html'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})

try:
    with urllib.request.urlopen(req, context=ctx, timeout=20) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        print(f"HTML fetched, length: {len(html)}")
        
        # Save HTML for inspection
        with open('du_lieu/trang_1710.html', 'w', encoding='utf-8') as f:
            f.write(html)
            
        links = re.findall(r'href=[\'"]([^\'"]+)[\'"]', html)
        pdf_links = [l for l in links if '.pdf' in l.lower()]
        print("PDF links found:")
        for pl in pdf_links:
            print(" -", pl)
            
        # Download PDFs
        for idx, pl in enumerate(pdf_links):
            if not pl.startswith('http'):
                if pl.startswith('/'):
                    full_url = 'https://utt.edu.vn' + pl
                else:
                    full_url = 'https://utt.edu.vn/' + pl
            else:
                full_url = pl
                
            print(f"Downloading PDF from: {full_url}")
            pdf_name = f"du_lieu/quy_che_1710_tap_{idx+1}.pdf"
            pdf_req = urllib.request.Request(full_url, headers={'User-Agent': 'Mozilla/5.0'})
            try:
                with urllib.request.urlopen(pdf_req, context=ctx, timeout=30) as p_resp:
                    content = p_resp.read()
                    with open(pdf_name, 'wb') as pf:
                        pf.write(content)
                    print(f"Saved {pdf_name}, size: {len(content)} bytes")
            except Exception as pe:
                print(f"Error downloading {full_url}: {pe}")
except Exception as e:
    print(f"Error fetching page: {e}")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys, threading, json, signal, socket
from urllib.parse import urlparse
import urllib.request
import urllib.error
import html.parser
import ssl
import re

# Desactivar verificación SSL
ssl._create_default_https_context = ssl._create_unverified_context

# -------- colores --------
def tty(): return sys.stdout.isatty()
def c(s, code): return f"\033[{code}m{s}\033[0m" if tty() else s
BOLD=lambda s:c(s,"1"); RED=lambda s:c(s,"31"); GRN=lambda s:c(s,"32")
YEL=lambda s:c(s,"33"); BLU=lambda s:c(s,"34"); CYN=lambda s:c(s,"36")

stop_flag = False
def handle_sigint(sig, frame):
    global stop_flag
    stop_flag = True
    print(YEL("\n[!] Interrumpido por el usuario"))
signal.signal(signal.SIGINT, handle_sigint)

def truncate(s, n):
    s = (s or "").replace("\r"," ").replace("\n"," ")
    return s if len(s)<=n else s[:n-1]+"…"

# --- DNS (cacheado) ---
_dns_cache = {}
socket.setdefaulttimeout(2.5)
def resolve_ip(host: str) -> str:
    if not host:
        return "-"
    if host in _dns_cache:
        return _dns_cache[host]
    try:
        infos = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
        ipv4 = next((ai[4][0] for ai in infos if ai[0] == socket.AF_INET), None)
        ip = ipv4 or (infos[0][4][0] if infos else None)
        _dns_cache[host] = ip or "-"
        return _dns_cache[host]
    except Exception:
        _dns_cache[host] = "-"
        return "-"

class TitleExtractor(html.parser.HTMLParser):
    """Extrae el título de una página HTML"""
    def __init__(self):
        super().__init__()
        self.title = None
        self.in_title = False
    
    def handle_starttag(self, tag, attrs):
        if tag.lower() == 'title':
            self.in_title = True
    
    def handle_endtag(self, tag):
        if tag.lower() == 'title':
            self.in_title = False
    
    def handle_data(self, data):
        if self.in_title and not self.title:
            self.title = data.strip()

def get_title(html: str) -> str:
    """Extrae el título de HTML"""
    try:
        extractor = TitleExtractor()
        extractor.feed(html[:2000])  # Solo primeros 2000 caracteres
        return extractor.title or "-"
    except Exception:
        return "-"

def probe_url(url: str) -> dict:
    """Prueba una URL y retorna status, title, IP"""
    result = {
        "url": url,
        "status_code": "-",
        "title": "-",
        "ip": "-"
    }
    
    host = urlparse(url).hostname
    if not host:
        return result
    
    result["ip"] = resolve_ip(host)
    
    # Intentar conexión HTTP
    for proto_url in [url, url.replace("https://", "http://")]:
        try:
            request = urllib.request.Request(
                proto_url,
                headers={'User-Agent': 'Mozilla/5.0', 'Accept-Encoding': 'gzip, deflate'}
            )
            response = urllib.request.urlopen(request, timeout=5)
            
            result["status_code"] = response.status
            
            # Intentar leer HTML para extraer título
            try:
                content = response.read(50000).decode('utf-8', errors='ignore')
                result["title"] = get_title(content)
            except Exception:
                pass
            
            response.close()
            return result
            
        except urllib.error.HTTPError as e:
            result["status_code"] = e.code
            # Intentar leer título del error también
            try:
                content = e.read(50000).decode('utf-8', errors='ignore')
                result["title"] = get_title(content)
            except Exception:
                pass
            return result
        except (urllib.error.URLError, socket.timeout, Exception):
            continue
    
    return result

def generate_subdominios(domain: str) -> list:
    """Genera lista de subdominios comunes a probar"""
    subdominios = [
        'www', 'mail', 'ftp', 'localhost', 'webmail', 'smtp', 'pop',
        'ns1', 'webdisk', 'ns2', 'cpanel', 'whm', 'autodiscover',
        'autoconfig', 'm', 'admin', 'api', 'dashboard', 'dev', 'test',
        'staging', 'prod', 'production', 'blog', 'shop', 'store',
        'cdn', 'static', 'assets', 'images', 'videos', 'download',
        'downloads', 'support', 'help', 'docs', 'documentation',
        'wiki', 'forum', 'community', 'chat', 'slack', 'teams',
        'app', 'apps', 'mobile', 'android', 'ios', 'git', 'github',
        'gitlab', 'bitbucket', 'jenkins', 'analytics', 'metrics',
        'monitoring', 'status', 'health', 'about', 'careers', 'contact',
        'privacy', 'terms', 'tos', 'legal', 'security', 'bug-bounty',
        'api-v1', 'v1', 'v2', 'beta', 'alpha', 'demo', 'sandbox',
        'test-api', 'api-test', 'staging-api', 'old', 'legacy',
        'internal', 'private', 'secure', 'portal', 'panel'
    ]
    return [f"{sub}.{domain}" for sub in subdominios]

def main():
    if len(sys.argv) != 2:
        print(f"Uso: python3 {sys.argv[0]} dominio.com")
        sys.exit(1)
    
    domain = sys.argv[1].strip().lower()
    
    print(BOLD(CYN(f"\n▌ Live subdomain probe ({domain}) — búsqueda local + verificación HTTP\n")))
    print(BOLD(f"{'STATUS':<8} │ {'URL':<60} │ {'TITLE':<45} │ IP"))
    print("─" * 150)
    
    subdominios = generate_subdominios(domain)
    lock = threading.Lock()
    resultados = []
    
    def probar_subdominio(subdominio):
        global stop_flag
        if stop_flag:
            return
        
        for protocolo in ['https', 'http']:
            if stop_flag:
                return
            
            url = f"{protocolo}://{subdominio}"
            result = probe_url(url)
            
            if result["status_code"] != "-":
                # Color por rango de status
                status = result["status_code"]
                if isinstance(status, str) and status.isdigit():
                    s = int(status)
                else:
                    s = status if isinstance(status, int) else 0
                
                if 200 <= s < 300:
                    scol = GRN
                elif 300 <= s < 400:
                    scol = CYN
                elif 400 <= s < 600:
                    scol = RED
                else:
                    scol = BLU
                
                with lock:
                    print(f"{scol(f'[{status}]'):<8} │ {truncate(url, 60):<60} │ {truncate(result['title'], 45):<45} │ {result['ip']}", flush=True)
                    resultados.append(result)
                break  # Si encontramos respuesta, pasar al siguiente subdominio
    
    # Usar threads para paralelizar
    threads = []
    max_threads = 15
    
    for subdominio in subdominios:
        if stop_flag:
            break
        
        # Esperar si hay demasiados threads activos
        while len([t for t in threads if t.is_alive()]) >= max_threads:
            if stop_flag:
                break
            for t in threads:
                if not t.is_alive():
                    threads.remove(t)
        
        t = threading.Thread(target=probar_subdominio, args=(subdominio,), daemon=True)
        t.start()
        threads.append(t)
    
    # Esperar a que terminen todos
    for t in threads:
        try:
            t.join(timeout=30)
        except Exception:
            pass
    
    print("─" * 150)
    print(BOLD(f"\n[✓] Total encontrados: {len(resultados)}\n"))

if __name__=="__main__":
    main()

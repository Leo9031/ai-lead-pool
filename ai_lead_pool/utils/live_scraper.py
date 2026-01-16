"""
LIVE Web Scraping - Scraping in tempo reale usando DuckDuckGo Search API
Cerca aziende REALI a Brisbane e ovunque nel mondo.
INCLUDE RATE LIMITING per rimanere GRATIS!
"""
import requests
from bs4 import BeautifulSoup
import re
import time
import logging
from typing import List, Dict, Any, Optional
from urllib.parse import quote_plus
import random

# Import rate limiter
try:
    from .rate_limiter import check_limit, record_usage, get_remaining
    HAS_RATE_LIMITER = True
except ImportError:
    HAS_RATE_LIMITER = False
    def check_limit(x): return True
    def record_usage(x, y=1): pass
    def get_remaining(x): return float('inf')

# Import database Brisbane
try:
    from .brisbane_db import get_brisbane_businesses, BRISBANE_BUSINESSES
    HAS_BRISBANE_DB = True
except ImportError:
    HAS_BRISBANE_DB = False

try:
    from duckduckgo_search import DDGS
    HAS_DDGS = True
except ImportError:
    HAS_DDGS = False
    logging.warning("duckduckgo_search non installato. Installa con: pip install duckduckgo_search")

logger = logging.getLogger(__name__)


class LiveWebScraper:
    """
    Scraper LIVE che cerca aziende in tempo reale usando DuckDuckGo.
    Trova aziende REALI con nomi, telefoni, indirizzi e siti web.
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-AU,en;q=0.9',
        })
        self.delay_min = 0.3
        self.delay_max = 0.8
    
    def _random_delay(self):
        """Delay tra richieste."""
        time.sleep(random.uniform(self.delay_min, self.delay_max))
    
    def search_businesses(self, 
                         sector: str, 
                         location: str = "Brisbane",
                         country: str = "Australia",
                         max_results: int = 15) -> List[Dict[str, Any]]:
        """
        Cerca aziende REALI in tempo reale.
        SEMPRE scraping online PRIMA, database solo come fallback!
        
        Args:
            sector: Tipo di attività (es. "restaurant", "plumber", "dentist")
            location: Città/zona (es. "Brisbane", "Brisbane CBD")
            country: Paese
            max_results: Numero massimo risultati
        """
        all_businesses = []
        
        logger.info(f"🔍 LIVE SCRAPING: {sector} in {location}, {country}")
        
        # SEMPRE SCRAPING ONLINE PRIMA!
        if HAS_DDGS:
            if not check_limit("duckduckgo"):
                logger.warning(f"⚠️ Limite DuckDuckGo raggiunto!")
            else:
                logger.info("🦆 Scraping LIVE con DuckDuckGo...")
                
                # Query ottimizzate per paese
                is_italy = country.lower() in ['italia', 'italy', 'it']
                is_australia = country.lower() in ['australia', 'au']
                
                if is_italy:
                    queries = [
                        f'{sector} {location} telefono indirizzo',
                        f'{sector} {location} contatti sito',
                        f'"{sector}" "{location}" telefono email',
                        f'{sector} vicino {location} recensioni',
                    ]
                elif is_australia:
                    queries = [
                        f'{sector} {location} phone address site:.au',
                        f'{sector} {location} contact number',
                        f'"{sector}" near "{location}" business',
                    ]
                else:
                    queries = [
                        f'{sector} {location} {country} phone contact',
                        f'"{sector}" near "{location}" address phone',
                        f'{sector} business {location} contact number',
                    ]
                
                try:
                    ddgs = DDGS()
                    
                    for query in queries:
                        if len(all_businesses) >= max_results:
                            break
                        
                        if not check_limit("duckduckgo"):
                            logger.warning("⚠️ Limite DuckDuckGo raggiunto durante ricerca")
                            break
                        
                        logger.info(f"   🔎 Query: {query}")
                        
                        try:
                            results = ddgs.text(query, max_results=max_results * 2)
                            record_usage("duckduckgo")
                            
                            for r in results:
                                business = self._parse_ddg_result(r, location, is_italy)
                                if business and business.get('nome'):
                                    if self._is_valid_business(business):
                                        all_businesses.append(business)
                                
                                if len(all_businesses) >= max_results:
                                    break
                            
                            self._random_delay()
                            
                        except Exception as e:
                            logger.warning(f"   Errore query: {e}")
                            continue
                        
                except Exception as e:
                    logger.error(f"Errore DuckDuckGo: {e}")
        
        # FALLBACK: Solo se scraping online non ha trovato nulla
        if not all_businesses and HAS_BRISBANE_DB:
            if country.lower() in ['australia', 'au'] and 'brisbane' in location.lower():
                logger.warning("⚠️ Scraping fallito, uso database fallback Brisbane...")
                db_results = get_brisbane_businesses(sector, location, max_results)
                if db_results:
                    all_businesses.extend(db_results)
                    logger.info(f"   📦 Trovate {len(db_results)} aziende nel database fallback")
        
        # Rimuovi duplicati
        unique = self._remove_duplicates(all_businesses)
        
        logger.info(f"✅ TOTALE: {len(unique)} aziende trovate via scraping")
        return unique[:max_results]
    
    def _parse_ddg_result(self, result: Dict, location: str, is_italy: bool = False) -> Optional[Dict]:
        """Estrae dati business da risultato DuckDuckGo."""
        try:
            title = result.get('title', '')
            body = result.get('body', '')
            href = result.get('href', '')
            
            business = {
                'nome': None,
                'indirizzo': None,
                'citta': location,
                'telefono': None,
                'website': None,
                'email': None,
                'rating': None,
                'fonte': 'DuckDuckGo'
            }
            
            # Nome - pulisci da suffissi comuni
            name = re.split(r'\s*[-|–—]\s*(?:Home|About|Contact|Menu|Reviews|Yelp|TripAdvisor|Facebook|Google|Pagine Gialle|Wikipedia)', title, flags=re.I)[0]
            name = name.strip()
            if len(name) > 2 and len(name) < 100:
                business['nome'] = name
            
            # Website - evita social e directory
            exclude_sites = ['facebook.com', 'yelp.com', 'tripadvisor', 'zomato', 'instagram', 
                           'twitter', 'linkedin', 'youtube', 'wikipedia', 'paginegialle.it',
                           'google.com', 'bing.com', 'baidu.com', 'zhidao.baidu', 'zhihu.com']
            if href and not any(x in href.lower() for x in exclude_sites):
                business['website'] = href
            
            # Cerca telefono nel body
            text = f"{title} {body}"
            
            if is_italy:
                # Pattern telefoni italiani
                phone_patterns = [
                    r'\+39\s*\d{2,4}\s*\d{4,7}',           # +39 02 12345678
                    r'(?:0\d{1,3})\s*\d{4,8}',             # 02 12345678, 0512 123456
                    r'(?:3\d{2})\s*\d{3}\s*\d{4}',         # 320 123 4567 (cellulare)
                    r'(?:tel|telefono)[:\s]*(\d[\d\s-]{8,})',  # Tel: 02-1234567
                ]
            else:
                # Pattern Australia/International
                phone_patterns = [
                    r'\(0[2-9]\)\s*\d{4}\s*\d{4}',   # (07) 1234 5678
                    r'0[2-9]\d{2}\s*\d{3}\s*\d{3}',  # 0412 345 678
                    r'0[2-9]\s*\d{4}\s*\d{4}',       # 07 1234 5678
                    r'\+61\s*[2-9]\s*\d{4}\s*\d{4}', # +61 7 1234 5678
                    r'1[38]00\s*\d{3}\s*\d{3}',      # 1300/1800
                ]
            
            for pattern in phone_patterns:
                match = re.search(pattern, text, re.I)
                if match:
                    phone = match.group(0).strip()
                    phone = re.sub(r'^(?:tel|telefono)[:\s]*', '', phone, flags=re.I)
                    business['telefono'] = phone
                    break
            
            # Cerca indirizzo
            if is_italy:
                addr_patterns = [
                    r'[Vv]ia\s+[\w\s]+,?\s*\d+',          # Via Roma, 123
                    r'[Pp]iazza\s+[\w\s]+,?\s*\d*',       # Piazza Duomo
                    r'[Cc]orso\s+[\w\s]+,?\s*\d+',        # Corso Italia, 45
                ]
            else:
                addr_patterns = [
                    r'\d+[A-Za-z]?\s+[\w\s]+(?:Street|St|Road|Rd|Avenue|Ave|Drive|Dr|Lane|Ln|Crescent|Cr)[\w\s,]*(?:QLD|Queensland)[\s,]*\d{4}',
                    r'\d+[A-Za-z]?/?\d*\s+[\w\s]+,?\s*(?:Brisbane|Fortitude Valley|South Bank|West End|New Farm|Paddington|Milton|Toowong)[\w\s,]*\d{4}',
                ]
            
            for pattern in addr_patterns:
                match = re.search(pattern, text, re.I)
                if match:
                    business['indirizzo'] = match.group(0).strip()
                    break
            
            # Cerca email
            email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
            if email_match:
                email = email_match.group(0)
                if not any(x in email.lower() for x in ['example', 'test', 'noreply', '.png', '.jpg']):
                    business['email'] = email
            
            return business if business['nome'] else None
            
        except Exception as e:
            logger.error(f"Errore parsing: {e}")
            return None
    
    def _is_valid_business(self, business: Dict) -> bool:
        """Verifica se è un business valido (non una lista o directory)."""
        name = business.get('nome', '').lower()
        website = business.get('website', '').lower() if business.get('website') else ''
        
        # Escludi directory, liste e siti non rilevanti
        exclude_patterns = [
            'best ', 'top 10', 'top 20', 'top 5', 'list of', 
            'guide to', 'directory', 'near you', 'find a',
            'search for', 'compare', 'wikipedia', 'booking.com',
            'wotif', 'agoda', 'hotels.com', 'expedia',
            '百度', '知乎', 'baidu', 'zhidao', 'zhihu', 'weibo',
            '请问', '如何', '什么', 'quora', 'reddit',
            'migliori', 'classifica', 'recensioni', 'confronta'
        ]
        
        for pattern in exclude_patterns:
            if pattern in name or pattern in website:
                return False
        
        # Escludi se il sito è di un dominio non business
        bad_domains = ['.cn', 'baidu.com', 'zhihu.com', 'weibo.com', 'qq.com']
        for domain in bad_domains:
            if domain in website:
                return False
        
        # Nome deve essere ragionevole (no caratteri cinesi/giapponesi)
        if len(name) < 3 or len(name) > 80:
            return False
        
        # Escludi se ha troppi caratteri non-ASCII (probabilmente cinese/giapponese)
        non_ascii = sum(1 for c in name if ord(c) > 127)
        if non_ascii > len(name) * 0.3:  # più del 30% non-ASCII
            return False
        
        return True
    
    def _remove_duplicates(self, businesses: List[Dict]) -> List[Dict]:
        """Rimuove duplicati basandosi sul nome normalizzato."""
        seen = set()
        unique = []
        
        for b in businesses:
            name = b.get('nome', '').lower().strip()
            name_normalized = re.sub(r'[^\w\s]', '', name)
            name_normalized = re.sub(r'\s+', ' ', name_normalized).strip()
            
            if name_normalized and name_normalized not in seen:
                seen.add(name_normalized)
                unique.append(b)
        
        return unique


class LiveWebsiteAnalyzer:
    """Analizza siti web in tempo reale."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.timeout = 10
    
    def analyze(self, url: str) -> Dict[str, Any]:
        """Analisi LIVE di un sito web."""
        
        result = {
            'url': url,
            'exists': False,
            'accessible': False,
            'response_time_ms': None,
            'status_code': None,
            'has_ssl': False,
            'is_mobile_friendly': False,
            'has_contact_form': False,
            'has_social_links': False,
            'technology_stack': [],
            'seo_issues': [],
            'problems': [],
            'overall_score': 0
        }
        
        if not url:
            result['problems'] = ['NO_WEBSITE']
            return result
        
        # Normalizza URL
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        result['url'] = url
        result['has_ssl'] = url.startswith('https://')
        
        try:
            start = time.time()
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            response_time = (time.time() - start) * 1000
            
            result['exists'] = True
            result['response_time_ms'] = round(response_time)
            result['status_code'] = response.status_code
            result['accessible'] = response.status_code == 200
            
            if response.status_code == 200:
                self._analyze_content(response.text, result)
            
        except requests.exceptions.SSLError:
            result['exists'] = True
            result['problems'].append('SSL_ERROR')
            try:
                http_url = url.replace('https://', 'http://')
                resp = self.session.get(http_url, timeout=self.timeout)
                if resp.status_code == 200:
                    result['accessible'] = True
                    result['has_ssl'] = False
                    result['problems'].append('NO_SSL')
                    self._analyze_content(resp.text, result)
            except:
                pass
                
        except requests.exceptions.Timeout:
            result['exists'] = True
            result['problems'].append('TIMEOUT')
            
        except requests.exceptions.ConnectionError:
            result['problems'].append('CONNECTION_ERROR')
            
        except Exception as e:
            result['problems'].append('ERROR')
            logger.error(f"Errore analisi {url}: {e}")
        
        result['overall_score'] = self._calculate_score(result)
        return result
    
    def _analyze_content(self, html: str, result: Dict):
        """Analizza contenuto HTML."""
        soup = BeautifulSoup(html, 'html.parser')
        html_lower = html.lower()
        
        # Mobile friendly
        if soup.find('meta', attrs={'name': 'viewport'}):
            result['is_mobile_friendly'] = True
        else:
            result['problems'].append('NOT_MOBILE_FRIENDLY')
        
        # SEO
        if not soup.find('title') or not soup.find('title').text.strip():
            result['seo_issues'].append('NO_TITLE')
            result['problems'].append('POOR_SEO')
        
        if not soup.find('meta', attrs={'name': 'description'}):
            result['seo_issues'].append('NO_META_DESCRIPTION')
        
        # Contact form
        forms = soup.find_all('form')
        for form in forms:
            form_text = str(form).lower()
            if any(x in form_text for x in ['contact', 'enquir', 'message', 'email']):
                result['has_contact_form'] = True
                break
        
        # Social links
        social = ['facebook', 'instagram', 'linkedin', 'twitter', 'youtube']
        for s in social:
            if s in html_lower:
                result['has_social_links'] = True
                break
        
        # Technology detection
        techs = {
            'wordpress': ['wp-content', 'wordpress'],
            'shopify': ['shopify', 'cdn.shopify'],
            'wix': ['wix.com', 'wixstatic'],
            'squarespace': ['squarespace'],
            'react': ['react', '_next'],
            'bootstrap': ['bootstrap'],
        }
        
        for tech, patterns in techs.items():
            if any(p in html_lower for p in patterns):
                result['technology_stack'].append(tech.title())
        
        # Design obsoleto
        old_html = ['<table', 'bgcolor=', '<font', '<center>', 'frameset']
        if sum(1 for p in old_html if p in html_lower) >= 2:
            result['problems'].append('OUTDATED_DESIGN')
    
    def _calculate_score(self, result: Dict) -> int:
        """Calcola score 0-100."""
        if not result['exists']:
            return 0
        if not result['accessible']:
            return 10
        
        score = 50
        
        if result['has_ssl']:
            score += 15
        if result['is_mobile_friendly']:
            score += 15
        if result['has_contact_form']:
            score += 5
        if result['has_social_links']:
            score += 5
        if not result['seo_issues']:
            score += 10
        
        score -= len(result['problems']) * 5
        
        return max(0, min(100, score))


class LiveContactFinder:
    """Trova contatti in tempo reale dai siti web."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def find_contacts(self, website: str, business_name: str = "") -> Dict[str, Any]:
        """Cerca contatti reali dal sito."""
        contacts = {
            'email': None,
            'phone': None,
            'address': None,
            'social': {}
        }
        
        if not website:
            return contacts
        
        if not website.startswith('http'):
            website = 'https://' + website
        
        try:
            resp = self.session.get(website, timeout=10)
            if resp.status_code == 200:
                self._extract_from_html(resp.text, contacts)
            
            # Prova pagine contact
            if not contacts['email']:
                contact_paths = ['/contact', '/contact-us', '/about', '/about-us']
                for path in contact_paths:
                    try:
                        url = website.rstrip('/') + path
                        resp = self.session.get(url, timeout=5)
                        if resp.status_code == 200:
                            self._extract_from_html(resp.text, contacts)
                            if contacts['email']:
                                break
                    except:
                        continue
            
        except Exception as e:
            logger.error(f"Errore ricerca contatti: {e}")
        
        return contacts
    
    def _extract_from_html(self, html: str, contacts: Dict):
        """Estrae contatti da HTML."""
        
        # Email
        if not contacts['email']:
            emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', html)
            for email in emails:
                if not any(x in email.lower() for x in ['example', 'test', 'noreply', '.png', '.jpg', 'sentry']):
                    contacts['email'] = email
                    break
        
        # Phone
        if not contacts['phone']:
            patterns = [
                r'\(0[2-9]\)\s*\d{4}\s*\d{4}',
                r'0[2-9]\d{2}\s*\d{3}\s*\d{3}',
                r'0[2-9]\s*\d{4}\s*\d{4}',
                r'\+61\s*[2-9]\s*\d{4}\s*\d{4}',
                r'1[38]00\s*\d{3}\s*\d{3}',
            ]
            for pattern in patterns:
                match = re.search(pattern, html)
                if match:
                    contacts['phone'] = match.group(0)
                    break
        
        # Social
        soup = BeautifulSoup(html, 'html.parser')
        social_domains = {
            'facebook.com': 'facebook',
            'instagram.com': 'instagram',
            'linkedin.com': 'linkedin',
            'twitter.com': 'twitter',
        }
        
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            for domain, name in social_domains.items():
                if domain in href and name not in contacts['social']:
                    contacts['social'][name] = href

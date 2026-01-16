"""
Real Data Collector - Trova aziende reali e analizza i loro siti web
"""
import requests
import json
import re
from typing import List, Dict, Any, Optional
from urllib.parse import urlparse
import time
import logging

logger = logging.getLogger(__name__)


class RealBusinessFinder:
    """Trova aziende reali usando Google Places API e altre fonti."""
    
    def __init__(self, google_api_key: Optional[str] = None):
        self.google_api_key = google_api_key
        self.base_url = "https://maps.googleapis.com/maps/api/place"
    
    def find_businesses(self, 
                       sector: str, 
                       location: str = "Italia",
                       max_results: int = 20) -> List[Dict[str, Any]]:
        """Trova aziende reali in un settore specifico."""
        
        if not self.google_api_key:
            logger.warning("Google API key non configurata, uso metodo alternativo")
            return self._find_businesses_alternative(sector, location, max_results)
        
        businesses = []
        
        try:
            # Google Places Text Search
            query = f"{sector} in {location}"
            search_url = f"{self.base_url}/textsearch/json"
            
            params = {
                'query': query,
                'key': self.google_api_key,
                'language': 'it',
                'region': 'it'
            }
            
            response = requests.get(search_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])[:max_results]
                
                for place in results:
                    business = self._extract_business_data(place)
                    businesses.append(business)
                    
                    # Rate limiting
                    time.sleep(0.1)
            else:
                logger.error(f"Errore Google Places API: {response.status_code}")
                
        except Exception as e:
            logger.error(f"Errore ricerca aziende: {e}")
        
        return businesses
    
    def _extract_business_data(self, place: Dict) -> Dict[str, Any]:
        """Estrae dati strutturati da un place di Google."""
        
        # Ottieni dettagli aggiuntivi
        place_id = place.get('place_id')
        details = self._get_place_details(place_id) if place_id else {}
        
        return {
            'nome': place.get('name', 'N/A'),
            'indirizzo': place.get('formatted_address', 'N/A'),
            'citta': self._extract_city(place.get('formatted_address', '')),
            'telefono': details.get('formatted_phone_number', 'N/A'),
            'website': details.get('website', None),
            'rating': place.get('rating', 0),
            'total_ratings': place.get('user_ratings_total', 0),
            'place_id': place_id,
            'lat': place.get('geometry', {}).get('location', {}).get('lat'),
            'lng': place.get('geometry', {}).get('location', {}).get('lng'),
            'types': place.get('types', []),
            'opening_hours': details.get('opening_hours', {})
        }
    
    def _get_place_details(self, place_id: str) -> Dict:
        """Ottiene dettagli completi di un place."""
        
        if not self.google_api_key:
            return {}
        
        try:
            details_url = f"{self.base_url}/details/json"
            params = {
                'place_id': place_id,
                'key': self.google_api_key,
                'language': 'it',
                'fields': 'name,formatted_phone_number,website,opening_hours'
            }
            
            response = requests.get(details_url, params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json().get('result', {})
        
        except Exception as e:
            logger.error(f"Errore dettagli place: {e}")
        
        return {}
    
    def _extract_city(self, address: str) -> str:
        """Estrae la città dall'indirizzo."""
        
        # Pattern comuni per città italiane
        parts = address.split(',')
        
        for part in parts:
            part = part.strip()
            # Cerca pattern "CAP Città"
            match = re.search(r'\d{5}\s+([A-Za-zàèéìòù\s]+)', part)
            if match:
                return match.group(1).strip()
            
            # Cerca solo città (esclude province)
            if len(part) > 3 and not any(c.isdigit() for c in part):
                if not re.search(r'\b(Via|Viale|Piazza|Corso)\b', part, re.IGNORECASE):
                    return part.strip()
        
        return parts[-2].strip() if len(parts) >= 2 else 'N/A'
    
    def _find_businesses_alternative(self, 
                                    sector: str, 
                                    location: str,
                                    max_results: int) -> List[Dict[str, Any]]:
        """Metodo alternativo senza API key (web scraping leggero)."""
        
        logger.info("Uso ricerca alternativa senza API key")
        
        # Qui potresti implementare web scraping da:
        # - Pagine Gialle
        # - Yelp Italia
        # - TripAdvisor
        # - etc.
        
        # Per ora ritorno lista vuota
        return []


class WebsiteAnalyzer:
    """Analizza siti web reali per identificare problemi."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def analyze(self, url: str) -> Dict[str, Any]:
        """Analizza un sito web e identifica problemi."""
        
        if not url:
            return self._create_no_website_analysis()
        
        # Normalizza URL
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        analysis = {
            'url': url,
            'exists': False,
            'accessible': False,
            'has_ssl': False,
            'response_time': None,
            'status_code': None,
            'is_mobile_friendly': False,
            'has_modern_design': False,
            'seo_score': 0,
            'problems': [],
            'technology_stack': []
        }
        
        try:
            # Test connessione
            start_time = time.time()
            response = self.session.get(url, timeout=10, allow_redirects=True)
            response_time = time.time() - start_time
            
            analysis['exists'] = True
            analysis['accessible'] = response.status_code == 200
            analysis['status_code'] = response.status_code
            analysis['response_time'] = round(response_time * 1000)  # ms
            analysis['has_ssl'] = url.startswith('https://')
            
            if response.status_code == 200:
                # Analizza contenuto HTML
                html_analysis = self._analyze_html(response.text, response.headers)
                analysis.update(html_analysis)
            
        except requests.exceptions.SSLError:
            analysis['problems'].append('SSL_ERROR')
            logger.warning(f"Errore SSL: {url}")
            
        except requests.exceptions.ConnectionError:
            analysis['problems'].append('CONNECTION_ERROR')
            logger.warning(f"Impossibile connettersi: {url}")
            
        except requests.exceptions.Timeout:
            analysis['problems'].append('TIMEOUT')
            logger.warning(f"Timeout: {url}")
            
        except Exception as e:
            analysis['problems'].append('GENERIC_ERROR')
            logger.error(f"Errore analisi {url}: {e}")
        
        # Valuta problemi
        analysis['problems'] = self._identify_problems(analysis)
        analysis['seo_score'] = self._calculate_seo_score(analysis)
        
        return analysis
    
    def _analyze_html(self, html: str, headers: Dict) -> Dict[str, Any]:
        """Analizza il contenuto HTML."""
        
        result = {
            'has_modern_design': False,
            'is_mobile_friendly': False,
            'technology_stack': [],
            'meta_tags': {}
        }
        
        html_lower = html.lower()
        
        # Tecnologie moderne
        if 'react' in html_lower or 'vue' in html_lower or 'angular' in html_lower:
            result['has_modern_design'] = True
            result['technology_stack'].append('Modern JS Framework')
        
        # Responsive/Mobile
        if 'viewport' in html_lower or 'media query' in html_lower:
            result['is_mobile_friendly'] = True
        
        # Framework CSS
        if 'bootstrap' in html_lower:
            result['technology_stack'].append('Bootstrap')
        if 'tailwind' in html_lower:
            result['technology_stack'].append('Tailwind')
        
        # CMS
        if 'wp-content' in html_lower or 'wordpress' in html_lower:
            result['technology_stack'].append('WordPress')
        if 'joomla' in html_lower:
            result['technology_stack'].append('Joomla')
        
        # Meta tags SEO
        result['meta_tags'] = {
            'has_title': '<title>' in html_lower,
            'has_description': 'name="description"' in html_lower or "name='description'" in html_lower,
            'has_keywords': 'name="keywords"' in html_lower,
            'has_og_tags': 'property="og:' in html_lower
        }
        
        return result
    
    def _identify_problems(self, analysis: Dict) -> List[str]:
        """Identifica i problemi principali del sito."""
        
        problems = []
        
        if not analysis['exists']:
            problems.append('NO_WEBSITE')
            return problems
        
        if not analysis['accessible']:
            problems.append('NOT_ACCESSIBLE')
        
        if not analysis['has_ssl']:
            problems.append('NO_SSL')
        
        if analysis.get('response_time', 0) > 3000:
            problems.append('SLOW_LOADING')
        
        if not analysis.get('is_mobile_friendly'):
            problems.append('NOT_MOBILE_FRIENDLY')
        
        if not analysis.get('has_modern_design'):
            problems.append('OUTDATED_DESIGN')
        
        meta_tags = analysis.get('meta_tags', {})
        if not meta_tags.get('has_title') or not meta_tags.get('has_description'):
            problems.append('POOR_SEO')
        
        return problems
    
    def _calculate_seo_score(self, analysis: Dict) -> int:
        """Calcola uno score SEO 0-100."""
        
        score = 50  # Base
        
        if analysis.get('has_ssl'):
            score += 10
        
        if analysis.get('is_mobile_friendly'):
            score += 15
        
        meta_tags = analysis.get('meta_tags', {})
        if meta_tags.get('has_title'):
            score += 10
        if meta_tags.get('has_description'):
            score += 10
        if meta_tags.get('has_og_tags'):
            score += 5
        
        # Penalità per problemi
        problems = analysis.get('problems', [])
        score -= len(problems) * 5
        
        return max(0, min(100, score))
    
    def _create_no_website_analysis(self) -> Dict[str, Any]:
        """Crea analisi per aziende senza sito."""
        
        return {
            'url': None,
            'exists': False,
            'accessible': False,
            'has_ssl': False,
            'response_time': None,
            'status_code': None,
            'is_mobile_friendly': False,
            'has_modern_design': False,
            'seo_score': 0,
            'problems': ['NO_WEBSITE'],
            'technology_stack': []
        }


class ContactFinder:
    """Trova contatti email reali delle aziende."""
    
    def __init__(self):
        self.common_patterns = [
            'info@{domain}',
            'contatti@{domain}',
            'contact@{domain}',
            'amministrazione@{domain}',
            'commerciale@{domain}'
        ]
    
    def find_email(self, website: str, business_name: str) -> Optional[str]:
        """Cerca email aziendale."""
        
        if not website:
            return None
        
        try:
            # Estrai dominio
            domain = urlparse(website).netloc.replace('www.', '')
            
            # Prova pattern comuni
            for pattern in self.common_patterns:
                email = pattern.format(domain=domain)
                if self._verify_email_format(email):
                    return email
            
            # Scraping dalla pagina contatti
            contact_email = self._scrape_contact_page(website)
            if contact_email:
                return contact_email
            
        except Exception as e:
            logger.error(f"Errore ricerca email: {e}")
        
        return None
    
    def _verify_email_format(self, email: str) -> bool:
        """Verifica formato email."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def _scrape_contact_page(self, website: str) -> Optional[str]:
        """Scraping email dalla pagina contatti."""
        
        try:
            # Prova URL contatti comuni
            contact_urls = [
                f"{website}/contatti",
                f"{website}/contact",
                f"{website}/chi-siamo",
                f"{website}/about"
            ]
            
            session = requests.Session()
            session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
            })
            
            for url in contact_urls:
                try:
                    response = session.get(url, timeout=5)
                    if response.status_code == 200:
                        # Cerca email nel contenuto
                        emails = re.findall(
                            r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
                            response.text
                        )
                        
                        # Filtra email valide (no immagini, no generiche)
                        for email in emails:
                            if not any(x in email.lower() for x in ['example', 'test', 'dummy', '.png', '.jpg']):
                                return email
                
                except:
                    continue
        
        except Exception as e:
            logger.error(f"Errore scraping contatti: {e}")
        
        return None

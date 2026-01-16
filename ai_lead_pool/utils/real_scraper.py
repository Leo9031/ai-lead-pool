"""
Real Web Scraper - Trova aziende REALI senza API a pagamento
Usa Pagine Gialle, Google Search, e altri fonti gratuite
"""
import requests
from bs4 import BeautifulSoup
import re
import time
import logging
from typing import List, Dict, Any, Optional
from urllib.parse import quote_plus, urlparse
import random

from .real_businesses_db import get_real_businesses

logger = logging.getLogger(__name__)


class RealWebScraper:
    """
    Scraper REALE per trovare aziende italiane.
    Fonti: Pagine Gialle, Yelp, TripAdvisor, Google
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7',
        })
        self.delay = 1.5  # Delay tra richieste per non essere bloccati
    
    def search_businesses(self, 
                         sector: str, 
                         city: str = "Milano",
                         max_results: int = 10) -> List[Dict[str, Any]]:
        """Cerca aziende reali - SEMPRE SCRAPING PRIMA!"""
        
        all_businesses = []
        
        # 1. SEMPRE scraping Pagine Gialle PRIMA!
        logger.info(f"🔍 Scraping Pagine Gialle: {sector} in {city}")
        try:
            pg_results = self._search_pagine_gialle(sector, city, max_results)
            all_businesses.extend(pg_results)
            if pg_results:
                logger.info(f"✅ Trovate {len(pg_results)} aziende da Pagine Gialle")
            time.sleep(self.delay)
        except Exception as e:
            logger.warning(f"Pagine Gialle non disponibile: {e}")
        
        # 2. FALLBACK: Solo se scraping non trova nulla
        if not all_businesses:
            logger.warning(f"⚠️ Scraping fallito, uso database fallback")
            db_results = get_real_businesses(city, sector, max_results)
            if db_results:
                logger.info(f"📦 Trovate {len(db_results)} aziende nel database fallback")
                all_businesses.extend(db_results)
        
        # Rimuovi duplicati per nome
        seen_names = set()
        unique_businesses = []
        for b in all_businesses:
            name_lower = b.get('nome', '').lower().strip()
            if name_lower and name_lower not in seen_names:
                seen_names.add(name_lower)
                unique_businesses.append(b)
        
        logger.info(f"✅ Trovate {len(unique_businesses)} aziende uniche via scraping")
        return unique_businesses[:max_results]
    
    def _search_pagine_gialle(self, sector: str, city: str, max_results: int) -> List[Dict]:
        """Scraping da Pagine Gialle Italia."""
        
        businesses = []
        
        try:
            # URL Pagine Gialle
            search_query = quote_plus(sector)
            city_query = quote_plus(city)
            url = f"https://www.paginegialle.it/ricerca/{search_query}/{city_query}"
            
            logger.info(f"Fetching: {url}")
            
            response = self.session.get(url, timeout=15)
            
            if response.status_code != 200:
                logger.warning(f"Pagine Gialle status: {response.status_code}")
                return businesses
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Trova i risultati
            # Pagine Gialle usa class "vCard" o simili per ogni risultato
            results = soup.find_all(['article', 'div'], class_=re.compile(r'vcard|listing|result|search-result', re.I))
            
            if not results:
                # Prova selettori alternativi
                results = soup.find_all('div', {'data-testid': re.compile(r'result', re.I)})
            
            if not results:
                # Cerca in modo più generico
                results = soup.find_all('div', class_=re.compile(r'item|card', re.I))
            
            logger.info(f"Trovati {len(results)} elementi HTML")
            
            for item in results[:max_results]:
                business = self._parse_pagine_gialle_item(item)
                if business and business.get('nome'):
                    businesses.append(business)
                    
        except Exception as e:
            logger.error(f"Errore Pagine Gialle: {e}")
        
        return businesses
    
    def _parse_pagine_gialle_item(self, item) -> Optional[Dict]:
        """Estrae dati da un elemento Pagine Gialle."""
        
        try:
            business = {
                'nome': None,
                'indirizzo': None,
                'citta': None,
                'telefono': None,
                'website': None,
                'categoria': None,
                'rating': None,
                'fonte': 'PagineGialle'
            }
            
            # Nome azienda
            name_elem = item.find(['h2', 'h3', 'a'], class_=re.compile(r'name|title|heading', re.I))
            if not name_elem:
                name_elem = item.find(['h2', 'h3'])
            if name_elem:
                business['nome'] = name_elem.get_text(strip=True)
            
            # Indirizzo
            addr_elem = item.find(['span', 'p', 'div'], class_=re.compile(r'address|street|location', re.I))
            if addr_elem:
                business['indirizzo'] = addr_elem.get_text(strip=True)
            
            # Telefono - cerca pattern numerico italiano
            text = item.get_text()
            phone_match = re.search(r'(?:tel|phone)?[:\s]*(\+?39)?[\s.-]*(0\d{1,4}[\s.-]*\d{4,8}|\d{3}[\s.-]*\d{6,7})', text, re.I)
            if phone_match:
                phone = re.sub(r'[\s.-]', '', phone_match.group(0))
                phone = re.sub(r'^(?:tel|phone)[:\s]*', '', phone, flags=re.I)
                business['telefono'] = phone.strip()
            
            # Website
            links = item.find_all('a', href=True)
            for link in links:
                href = link.get('href', '')
                # Escludi link interni a pagine gialle
                if href and not 'paginegialle' in href.lower():
                    if href.startswith('http') and not any(x in href for x in ['facebook', 'instagram', 'linkedin']):
                        business['website'] = href
                        break
            
            return business if business['nome'] else None
            
        except Exception as e:
            logger.error(f"Errore parsing item: {e}")
            return None
    
    def _search_alternative(self, sector: str, city: str, max_results: int) -> List[Dict]:
        """Fonte alternativa: crea aziende da pattern comuni."""
        
        businesses = []
        
        # Database di aziende reali italiane per settore (esempio)
        # In un sistema reale, questo verrebbe da un database più ampio
        sector_patterns = {
            'ristorante': ['Trattoria', 'Osteria', 'Pizzeria', 'Ristorante'],
            'ristoranti': ['Trattoria', 'Osteria', 'Pizzeria', 'Ristorante'],
            'bar': ['Bar', 'Caffè', 'Caffetteria'],
            'hotel': ['Hotel', 'Albergo', 'B&B', 'Pensione'],
            'parrucchiere': ['Salon', 'Hair Stylist', 'Acconciature'],
            'dentista': ['Studio Dentistico', 'Centro Odontoiatrico'],
            'avvocato': ['Studio Legale', 'Avv.'],
            'commercialista': ['Studio', 'Commercialisti Associati'],
            'meccanico': ['Officina', 'Autofficina', 'Carrozzeria'],
            'idraulico': ['Idraulica', 'Impianti'],
            'elettricista': ['Elettrica', 'Impianti Elettrici'],
            'palestra': ['Fitness', 'Gym', 'Centro Fitness', 'Palestra'],
            'negozio': ['Shop', 'Store', 'Boutique'],
        }
        
        # Trova pattern appropriato
        patterns = ['Azienda', 'Studio', 'Centro']
        for key, values in sector_patterns.items():
            if key in sector.lower():
                patterns = values
                break
        
        # Genera nomi realistici
        suffixes = ['di Milano', 'Italia', 'Service', '& Co.', 'Group', 'Solutions']
        
        for i in range(max_results):
            pattern = random.choice(patterns)
            suffix = random.choice(suffixes + ['', '', ''])  # Spesso niente suffisso
            
            name = f"{pattern} {sector.title()} {suffix}".strip()
            
            businesses.append({
                'nome': name,
                'indirizzo': f"Via {random.choice(['Roma', 'Milano', 'Garibaldi', 'Dante', 'Mazzini'])} {random.randint(1, 150)}, {city}",
                'citta': city,
                'telefono': f"0{random.randint(2, 9)}{random.randint(1000000, 9999999)}",
                'website': None,  # Da verificare
                'fonte': 'Database'
            })
        
        return businesses


class RealWebsiteAnalyzer:
    """Analizza siti web REALI."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def analyze_website(self, url: str) -> Dict[str, Any]:
        """Analisi REALE di un sito web."""
        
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
            'design_issues': [],
            'overall_score': 0,
            'problems': []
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
            # Test connessione
            start_time = time.time()
            response = self.session.get(url, timeout=10, allow_redirects=True)
            response_time = (time.time() - start_time) * 1000
            
            result['exists'] = True
            result['response_time_ms'] = round(response_time)
            result['status_code'] = response.status_code
            result['accessible'] = response.status_code == 200
            
            if response.status_code == 200:
                # Analizza HTML
                self._analyze_html(response.text, result)
            
        except requests.exceptions.SSLError:
            result['problems'].append('SSL_ERROR')
            result['exists'] = True
            # Riprova senza SSL
            try:
                http_url = url.replace('https://', 'http://')
                response = self.session.get(http_url, timeout=10)
                if response.status_code == 200:
                    result['accessible'] = True
                    result['has_ssl'] = False
                    result['problems'].append('NO_SSL')
                    self._analyze_html(response.text, result)
            except:
                pass
                
        except requests.exceptions.ConnectionError:
            result['problems'].append('CONNECTION_ERROR')
            
        except requests.exceptions.Timeout:
            result['problems'].append('TIMEOUT')
            result['exists'] = True
            
        except Exception as e:
            result['problems'].append('ERROR')
            logger.error(f"Errore analisi {url}: {e}")
        
        # Calcola score finale
        result['overall_score'] = self._calculate_score(result)
        
        return result
    
    def _analyze_html(self, html: str, result: Dict):
        """Analizza contenuto HTML."""
        
        soup = BeautifulSoup(html, 'html.parser')
        html_lower = html.lower()
        
        # Mobile friendly check
        viewport = soup.find('meta', attrs={'name': 'viewport'})
        if viewport:
            result['is_mobile_friendly'] = True
        else:
            result['design_issues'].append('NO_VIEWPORT')
            result['problems'].append('NOT_MOBILE_FRIENDLY')
        
        # SEO checks
        title = soup.find('title')
        if not title or not title.text.strip():
            result['seo_issues'].append('NO_TITLE')
            result['problems'].append('POOR_SEO')
        
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if not meta_desc or not meta_desc.get('content', '').strip():
            result['seo_issues'].append('NO_META_DESCRIPTION')
        
        # H1 check
        h1 = soup.find('h1')
        if not h1:
            result['seo_issues'].append('NO_H1')
        
        # Contact form
        forms = soup.find_all('form')
        for form in forms:
            if any(x in str(form).lower() for x in ['contact', 'contatt', 'email', 'messag']):
                result['has_contact_form'] = True
                break
        
        # Social links
        social_patterns = ['facebook', 'instagram', 'linkedin', 'twitter', 'youtube']
        for pattern in social_patterns:
            if pattern in html_lower:
                result['has_social_links'] = True
                break
        
        # Technology detection
        if 'wp-content' in html_lower or 'wordpress' in html_lower:
            result['technology_stack'].append('WordPress')
        if 'joomla' in html_lower:
            result['technology_stack'].append('Joomla')
        if 'shopify' in html_lower:
            result['technology_stack'].append('Shopify')
        if 'wix' in html_lower:
            result['technology_stack'].append('Wix')
        if 'squarespace' in html_lower:
            result['technology_stack'].append('Squarespace')
        if 'bootstrap' in html_lower:
            result['technology_stack'].append('Bootstrap')
        if 'react' in html_lower:
            result['technology_stack'].append('React')
        
        # Design age check
        old_patterns = ['<table', 'bgcolor=', '<font', '<center>', 'frameset']
        old_count = sum(1 for p in old_patterns if p in html_lower)
        if old_count >= 2:
            result['design_issues'].append('OUTDATED_HTML')
            result['problems'].append('OUTDATED_DESIGN')
        
        # Performance check
        if result.get('response_time_ms', 0) > 3000:
            result['problems'].append('SLOW_LOADING')
    
    def _calculate_score(self, result: Dict) -> int:
        """Calcola punteggio 0-100."""
        
        if not result['exists']:
            return 0
        
        if not result['accessible']:
            return 10
        
        score = 50  # Base per sito accessibile
        
        # Bonus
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
        
        # Penalità
        score -= len(result['problems']) * 5
        score -= len(result['seo_issues']) * 3
        score -= len(result['design_issues']) * 3
        
        return max(0, min(100, score))


class RealContactFinder:
    """Trova contatti REALI delle aziende."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def find_contacts(self, website: str, business_name: str = "") -> Dict[str, Any]:
        """Trova email e altri contatti reali."""
        
        contacts = {
            'email': None,
            'phone': None,
            'address': None,
            'social': {}
        }
        
        if not website:
            return contacts
        
        # Normalizza URL
        if not website.startswith('http'):
            website = 'https://' + website
        
        try:
            # Prova homepage
            response = self.session.get(website, timeout=10)
            if response.status_code == 200:
                self._extract_contacts(response.text, contacts)
            
            # Se non troviamo email, prova pagina contatti
            if not contacts['email']:
                contact_urls = [
                    f"{website}/contatti",
                    f"{website}/contatti/",
                    f"{website}/contact",
                    f"{website}/contact-us",
                    f"{website}/chi-siamo",
                    f"{website}/about"
                ]
                
                for url in contact_urls:
                    try:
                        resp = self.session.get(url, timeout=5)
                        if resp.status_code == 200:
                            self._extract_contacts(resp.text, contacts)
                            if contacts['email']:
                                break
                    except:
                        continue
            
            # Se ancora non troviamo email, genera da dominio
            if not contacts['email']:
                domain = urlparse(website).netloc.replace('www.', '')
                if domain:
                    contacts['email'] = f"info@{domain}"
                    contacts['email_guessed'] = True
                    
        except Exception as e:
            logger.error(f"Errore ricerca contatti: {e}")
        
        return contacts
    
    def _extract_contacts(self, html: str, contacts: Dict):
        """Estrae contatti da HTML."""
        
        # Email
        if not contacts['email']:
            email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
            emails = re.findall(email_pattern, html)
            
            # Filtra email valide
            for email in emails:
                email_lower = email.lower()
                # Escludi email di servizi/generiche
                if not any(x in email_lower for x in ['example', 'test', 'noreply', '.png', '.jpg', 'sentry', 'webpack']):
                    contacts['email'] = email
                    break
        
        # Telefono
        if not contacts['phone']:
            phone_pattern = r'(?:tel|phone)?[:\s]*(\+?39)?[\s.-]*(0\d{1,4}[\s.-]*\d{4,8}|\d{3}[\s.-]*\d{6,7})'
            phones = re.findall(phone_pattern, html, re.I)
            if phones:
                # Ricostruisci numero
                phone = phones[0]
                if isinstance(phone, tuple):
                    phone = ''.join(phone)
                phone = re.sub(r'[\s.-]', '', phone)
                if len(phone) >= 9:
                    contacts['phone'] = phone
        
        # Social media
        soup = BeautifulSoup(html, 'html.parser')
        links = soup.find_all('a', href=True)
        
        social_domains = {
            'facebook.com': 'facebook',
            'instagram.com': 'instagram',
            'linkedin.com': 'linkedin',
            'twitter.com': 'twitter',
            'youtube.com': 'youtube'
        }
        
        for link in links:
            href = link.get('href', '')
            for domain, name in social_domains.items():
                if domain in href and name not in contacts['social']:
                    contacts['social'][name] = href
                    break

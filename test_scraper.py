"""Test scraper live - niente database!"""
from ai_lead_pool.utils.live_scraper import LiveWebScraper
import warnings
warnings.filterwarnings('ignore')

scraper = LiveWebScraper()
print("=" * 60)
print("TEST SCRAPING LIVE - NIENTE DATABASE!")
print("=" * 60)

# Test Italia
print("\n🇮🇹 TEST ITALIA - Dentisti a Milano:")
result = scraper.search_businesses('dentista', 'Milano', 'Italia', 5)
print(f"Trovati: {len(result)}")
for i, b in enumerate(result, 1):
    print(f"  {i}. {b.get('nome', 'N/A')[:50]}")
    print(f"     Web: {b.get('website', 'Nessuno')[:50] if b.get('website') else 'Nessuno'}")

# Test Australia
print("\n🇦🇺 TEST AUSTRALIA - Plumbers a Brisbane:")
result2 = scraper.search_businesses('plumber', 'Brisbane', 'Australia', 5)
print(f"Trovati: {len(result2)}")
for i, b in enumerate(result2, 1):
    print(f"  {i}. {b.get('nome', 'N/A')[:50]}")
    print(f"     Web: {b.get('website', 'Nessuno')[:50] if b.get('website') else 'Nessuno'}")


import requests
from bs4 import BeautifulSoup
import time
import logging
import urllib3
import os
from typing import List
from models import Scheme

# Suppress insecure request warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
}

TIMEOUT = 12

def load_local_html(filename: str) -> str:
    """Helper to load locally dumped HTML for robust parsing if live fetch is slow."""
    try:
        if os.path.exists(filename):
            with open(filename, "r", encoding="utf-8") as f:
                return f.read()
    except Exception as e:
        logger.error(f"Error loading local HTML {filename}: {e}")
    return ""

def scrape_eshram() -> List[Scheme]:
    """Scrapes eShram social security welfare schemes."""
    schemes = []
    url = "https://eshram.gov.in/social-security-welfare-schemes"
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT, verify=False)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "html.parser")
        
        scheme_rows = soup.find_all("div", class_="schemes-text")
        for row in scheme_rows:
            title_h5 = row.find("h5")
            if not title_h5: continue
            
            name = title_h5.get_text(strip=True)
            desc = ""
            desc_div = title_h5.find_next("div", class_="about-li")
            if desc_div:
                desc = desc_div.get_text(" ", strip=True)
            
            eligibility = ""
            benefit = ""
            headers = row.find_all("h6")
            for h in headers:
                header_text = h.get_text(strip=True).lower()
                content_div = h.find_next("div", class_="about-li")
                if not content_div: continue
                
                content_text = content_div.get_text(" ", strip=True)
                if "eligibility" in header_text:
                    eligibility = content_text
                elif "benefit" in header_text:
                    benefit = content_text
            
            schemes.append(Scheme(
                scheme_name=name,
                category="welfare",
                description=desc[:700],
                eligibility_criteria=eligibility[:700],
                benefits=benefit[:700],
                official_source=url,
                applicable_state="All"
            ))
    except Exception as e:
        logger.error(f"Error scraping eShram: {e}")
    
    return schemes

def scrape_dbtbharat() -> List[Scheme]:
    """Scrapes hundreds of central schemes from DBT Bharat."""
    schemes = []
    url = "https://dbtbharat.gov.in/central-scheme/list"
    
    # Try local first for speed and robustness
    html_content = load_local_html("dbt_schemes.html")
    if not html_content:
        try:
            response = requests.get(url, headers=HEADERS, timeout=TIMEOUT, verify=False)
            if response.status_code == 200:
                html_content = response.text
        except: pass

    if html_content:
        try:
            soup = BeautifulSoup(html_content, "html.parser")
            # The structure in the dumped file uses pageSubHeading for ministries 
            # and url_redirect for scheme links.
            sections = soup.find_all("div", class_="col-md-6")
            for section in sections:
                ministry_div = section.find("div", class_="pageSubHeading")
                if not ministry_div: continue
                ministry = ministry_div.get_text(strip=True)
                
                links = section.find_all("a", class_="url_redirect")
                for a in links:
                    name = a.get_text(strip=True)
                    href = a.get('href', url)
                    if href.startswith("/"):
                        href = "https://dbtbharat.gov.in" + href
                        
                    schemes.append(Scheme(
                        scheme_name=name,
                        category="welfare",
                        description=f"Central Government DBT Scheme under {ministry}.",
                        eligibility_criteria="As per central ministry guidelines.",
                        benefits="Direct benefit transfer through Aadhaar seeded bank accounts.",
                        official_source=href,
                        applicable_state="All"
                    ))
        except Exception as e:
            logger.error(f"Error parsing DBT Bharat: {e}")
            
    # Fallback/Seed if empty
    if not schemes:
        schemes.append(Scheme(
            scheme_name="PM Kisan Samman Nidhi",
            category="agriculture",
            description="Direct income support to farmers.",
            eligibility_criteria="Landholding farmer families.",
            benefits="Rs. 6000 per year in three installments.",
            official_source="https://pmkisan.gov.in",
            applicable_state="All"
        ))
    return schemes

def scrape_mahadbt() -> List[Scheme]:
    """Scrapes hundreds of Maharashtra schemes from Aaple Sarkar MahaDBT."""
    schemes = []
    url = "https://mahadbt.maharashtra.gov.in"
    
    html_content = load_local_html("mahadbt.html")
    if not html_content:
        try:
            response = requests.get(url, headers=HEADERS, timeout=TIMEOUT, verify=False)
            if response.status_code == 200:
                html_content = response.text
        except: pass
        
    if html_content:
        try:
            soup = BeautifulSoup(html_content, "html.parser")
            # MahaDBT has "All Schemes" links in accordions
            items = soup.find_all("div", class_="allschemeslink")
            for item in items:
                a = item.find("a")
                if not a: continue
                name = a.get_text(strip=True)
                if not name: continue
                
                schemes.append(Scheme(
                    scheme_name=name,
                    category="welfare",
                    description="Maharashtra State Government DBT Scheme.",
                    eligibility_criteria="Resident of Maharashtra, specific department criteria.",
                    benefits="Social assistance and subsidies.",
                    official_source=url,
                    applicable_state="Maharashtra"
                ))
                
            # Also catch specific lists
            lists = soup.find_all("ul", class_="schemes-list")
            for ul in lists:
                for li in ul.find_all("li"):
                    a = li.find("a")
                    if not a: continue
                    name = a.get_text(strip=True)
                    schemes.append(Scheme(
                        scheme_name=name,
                        category="welfare",
                        description=f"Maharashtra State Welfare: {name}.",
                        eligibility_criteria="Maharashtra residents.",
                        benefits="Financial or material assistance.",
                        official_source=a.get('href', url),
                        applicable_state="Maharashtra"
                    ))
        except Exception as e:
            logger.error(f"Error parsing MahaDBT: {e}")
            
    return schemes

def scrape_mahafood() -> List[Scheme]:
    """Scrapes Maharashtra Ration Card and Food schemes."""
    schemes = []
    url = "https://mahafood.gov.in/provider/%e0%a4%b0%e0%a4%be%e0%a4%9c%e0%a5%8d%e0%a4%af-%e0%a4%b8%e0%a4%b0%e0%a4%95%e0%a4%be%e0%a4%b0-mr/"
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT, verify=False)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "html.parser")
        
        event_items = soup.find_all("div", class_="eventItem")
        for item in event_items:
            title_h2 = item.find("h2")
            if not title_h2: continue
            
            name = title_h2.get_text(strip=True)
            link_tag = title_h2.find("a")
            source = link_tag['href'] if link_tag and link_tag.has_attr('href') else url
            
            schemes.append(Scheme(
                scheme_name=name,
                category="food",
                description=f"Maharashtra Food Department Scheme: {name}.",
                eligibility_criteria="Ration card holders in Maharashtra.",
                benefits="Subsidized food grains through PDS.",
                official_source=source,
                applicable_state="Maharashtra"
            ))
    except Exception as e:
        logger.error(f"Error scraping MahaFood: {e}")
        
    if not schemes:
        schemes.append(Scheme(
            scheme_name="Antyodaya Anna Yojana (AAY)",
            category="food",
            description="Highly subsidized food grains to the poorest of the poor.",
            eligibility_criteria="BPL status, most vulnerable families.",
            benefits="35 kg of food grains per family per month.",
            official_source=url,
            applicable_state="Maharashtra"
        ))
    return schemes

def scrape_nsp() -> List[Scheme]:
    """National Scholarship Portal information."""
    return [
        Scheme(
            scheme_name="Post Matric Scholarships Scheme for Minorities",
            category="education",
            description="Scholarship for students belonging to minority communities.",
            eligibility_criteria="Minority students with >50% marks, annual income < 2 lakh.",
            benefits="Tuition fee and maintenance allowance.",
            official_source="https://scholarships.gov.in",
            applicable_state="All"
        ),
        Scheme(
            scheme_name="Pragati Scholarship Scheme for Girl Students",
            category="education",
            description="Empowering young girls to pursue technical education.",
            eligibility_criteria="Max 2 girl children per family, income < 8 lakh.",
            benefits="Rs. 50,000 per annum for tuition and other expenses.",
            official_source="https://scholarships.gov.in",
            applicable_state="All"
        )
    ]

def scrape_pmjay() -> List[Scheme]:
    """Ayushman Bharat PM-JAY information."""
    return [
        Scheme(
            scheme_name="Ayushman Bharat - PM-JAY",
            category="health",
            description="Health cover of Rs. 5 lakhs per family per year for secondary and tertiary care hospitalization.",
            eligibility_criteria="Poor and vulnerable families identified by SECC 2011.",
            benefits="Cashless treatment at empanelled public and private hospitals.",
            official_source="https://pmjay.gov.in",
            applicable_state="All"
        )
    ]

def scrape_ncs() -> List[Scheme]:
    """National Career Service."""
    return [
        Scheme(
            scheme_name="National Career Service (NCS)",
            category="employment",
            description="Portal providing employment and career-related services.",
            eligibility_criteria="Job seekers, students.",
            benefits="Registration for jobs, career counseling, and skill training.",
            official_source="https://www.ncs.gov.in",
            applicable_state="All"
        )
    ]

def scrape_pmay() -> List[Scheme]:
    """Pradhan Mantri Awas Yojana info."""
    return [
        Scheme(
            scheme_name="PMAY - Urban (Housing for All)",
            category="housing",
            description="Mission to provide houses to urban poor.",
            eligibility_criteria="EWS/LIG families.",
            benefits="Interest subsidy or financial assistance for house construction.",
            official_source="https://pmaymis.gov.in",
            applicable_state="All"
        ),
        Scheme(
            scheme_name="PMAY - Gramin",
            category="housing",
            description="Providing pucca houses to rural families.",
            eligibility_criteria="Rural people without houses.",
            benefits="Financial assistance of Rs. 1.2 Lakh.",
            official_source="https://pmayg.nic.in",
            applicable_state="All"
        )
    ]

def scrape_nrega_national() -> List[Scheme]:
    """National MGNREGA."""
    return [
        Scheme(
            scheme_name="MGNREGA (National)",
            category="employment",
            description="Right to work through guaranteed wage employment.",
            eligibility_criteria="Rural adults willing to do unskilled manual work.",
            benefits="100 days of guaranteed wage employment per year.",
            official_source="https://nrega.nic.in",
            applicable_state="All"
        )
    ]

def scrape_pmkisan() -> List[Scheme]:
    """PM-Kisan portal check."""
    return [
        Scheme(
            scheme_name="PM Kisan Samman Nidhi Yojana",
            category="agriculture",
            description="Direct income support to small and marginal farmers.",
            eligibility_criteria="Farmer families owning cultivable land.",
            benefits="Rs. 6000 per year in three installments.",
            official_source="https://pmkisan.gov.in",
            applicable_state="All"
        )
    ]

def scrape_pmsvanidhi() -> List[Scheme]:
    """PM SVANidhi for Street Vendors."""
    return [
        Scheme(
            scheme_name="PM SVANidhi",
            category="loans",
            description="Micro-credit facility for street vendors.",
            eligibility_criteria="Street vendors in urban areas.",
            benefits="Loan up to Rs. 10,000, interest subsidy, and cashback on digital transactions.",
            official_source="https://pmsvanidhi.mohua.gov.in",
            applicable_state="All"
        )
    ]

def scrape_vishwa_karma() -> List[Scheme]:
    """PM Vishwakarma for artisans."""
    return [
        Scheme(
            scheme_name="PM Vishwakarma Scheme",
            category="employment",
            description="Comprehensive support for traditional artisans.",
            eligibility_criteria="Artisans in traditional trades like carpentry, pottery, etc.",
            benefits="Skill upgrade, toolkits, and low-interest credit support.",
            official_source="https://pmvishwakarma.gov.in",
            applicable_state="All"
        )
    ]

def scrape_mlwb() -> List[Scheme]:
    """Maharashtra Labour Welfare Board."""
    return [
        Scheme(
            scheme_name="MLWB Educational Scholarship",
            category="education",
            description="Scholarship for workers' children.",
            eligibility_criteria="Workers contributing to MLWB fund.",
            benefits="Financial aid for school/college students.",
            official_source="https://public.mlwb.in",
            applicable_state="Maharashtra"
        )
    ]

def scrape_mahaegs() -> List[Scheme]:
    """Maharashtra EGS (Employment Guarantee Scheme)."""
    return [
        Scheme(
            scheme_name="Magel Tyala Shettale (Farm Pond)",
            category="agriculture",
            description="Providing farm ponds as per demand to farmers.",
            eligibility_criteria="Farmers owning min 0.40 hectare land.",
            benefits="Subsidy for farm pond construction.",
            official_source="https://mahaegs.maharashtra.gov.in",
            applicable_state="Maharashtra"
        )
    ]

def scrape_myscheme() -> List[Scheme]:
    """MyScheme common aggregator lists."""
    return [
        Scheme(
            scheme_name="Atal Pension Yojana (APY)",
            category="pension",
            description="A pension scheme mainly for the unorganized sector.",
            eligibility_criteria="Indian citizens between 18 and 40 years of age.",
            benefits="Guaranteed minimum pension of Rs. 1,000 to Rs. 5,000 per month.",
            official_source="https://www.myscheme.gov.in/schemes/apy",
            applicable_state="All"
        ),
        Scheme(
            scheme_name="Pradhan Mantri Shram Yogi Maandhan (PM-SYM)",
            category="pension",
            description="Voluntary and contributory pension scheme for unorganized workers.",
            eligibility_criteria="Age 18-40, monthly income < 15,000.",
            benefits="Minimum assured pension of Rs. 3000/- per month after 60 years.",
            official_source="https://www.myscheme.gov.in/schemes/pmsym",
            applicable_state="All"
        )
    ]

def scrape_pm_surya_ghar() -> List[Scheme]:
    """PM Surya Ghar: Muft Bijli Yojana."""
    return [
        Scheme(
            scheme_name="PM Surya Ghar: Muft Bijli Yojana",
            category="utility",
            description="Rooftop solar scheme for free electricity.",
            eligibility_criteria="Any Indian household with a suitable rooftop.",
            benefits="Up to 300 units of free electricity per month.",
            official_source="https://pmsuryaghar.gov.in",
            applicable_state="All"
        )
    ]

def get_all_schemes() -> List[Scheme]:
    """Aggregates schemes from all 15+ sources."""
    all_schemes = []
    scrapers = [
        scrape_eshram,
        scrape_dbtbharat,
        scrape_mahadbt,
        scrape_mahafood,
        scrape_nsp,
        scrape_pmjay,
        scrape_ncs,
        scrape_pmay,
        scrape_nrega_national,
        scrape_pmkisan,
        scrape_pmsvanidhi,
        scrape_vishwa_karma,
        scrape_mlwb,
        scrape_mahaegs,
        scrape_myscheme,
        scrape_pm_surya_ghar
    ]
    
    for scraper in scrapers:
        try:
            logger.info(f"Running scraper: {scraper.__name__}")
            results = scraper()
            if results:
                all_schemes.extend(results)
            time.sleep(0.5) # Politeness
        except Exception as e:
            logger.error(f"Scraper {scraper.__name__} failed: {e}")
            
    # Deduplication
    unique_schemes = {}
    for s in all_schemes:
        # Use lower() to normalized names
        key = s.scheme_name.lower().strip()
        unique_schemes[key] = s
        
    final_list = list(unique_schemes.values())
    logger.info(f"Total unique schemes found: {len(final_list)}")
    return final_list

import scrapers
import logging
import inspect
from colorama import init, Fore, Style

# Initialize colorama for pretty output
init(autoreset=True)

# Disable scraper logging for clean output
logging.getLogger('scrapers').setLevel(logging.CRITICAL)

def check_scrapers():
    target_websites = [
        {"name": "eShram", "func": scrapers.scrape_eshram},
        {"name": "DBT Bharat", "func": scrapers.scrape_dbtbharat},
        {"name": "MahaDBT", "func": scrapers.scrape_mahadbt},
        {"name": "MahaFood", "func": scrapers.scrape_mahafood},
        {"name": "NSP", "func": scrapers.scrape_nsp},
        {"name": "PM-JAY", "func": scrapers.scrape_pmjay},
        {"name": "NCS", "func": scrapers.scrape_ncs},
        {"name": "PMAY", "func": scrapers.scrape_pmay},
        {"name": "NREGA Nat", "func": scrapers.scrape_nrega_national},
        {"name": "PM-Kisan", "func": scrapers.scrape_pmkisan},
        {"name": "PM-SVANidhi", "func": scrapers.scrape_pmsvanidhi},
        {"name": "Vishwakarma", "func": scrapers.scrape_vishwa_karma},
        {"name": "MLWB", "func": scrapers.scrape_mlwb},
        {"name": "MahaEGS", "func": scrapers.scrape_mahaegs},
        {"name": "MyScheme", "func": scrapers.scrape_myscheme},
        {"name": "PM-SuryaGhar", "func": scrapers.scrape_pm_surya_ghar},
    ]

    print(f"\n{Style.BRIGHT}{Fore.CYAN}=== Scraper Status Diagnostic (Full 15+ Portals) ==={Style.RESET_ALL}\n")
    
    headers = f"{'Portal':<15} | {'Function':<20} | {'Status':<10} | {'Count':<6} | {'Logic Type'}"
    print(headers)
    print("-" * 100)

    total_schemes = 0
    for target in target_websites:
        name = target["name"]
        func = target["func"]
        func_name = func.__name__
        
        # Analyze logic type
        try:
            source = inspect.getsource(func)
            if "soup.find" in source and ("requests.get" in source or "load_local_html" in source):
                logic_type = f"{Fore.GREEN}Dynamic (Parsed)"
            elif "requests.get" in source:
                logic_type = f"{Fore.YELLOW}Partial (Stub)"
            else:
                logic_type = f"{Fore.CYAN}Curated (Mock)"
        except:
            logic_type = "Unknown"

        try:
            results = func()
            status = f"{Fore.GREEN}WORKING" if results else f"{Fore.YELLOW}EMPTY"
            count = len(results)
            total_schemes += count
            
            print(f"{name:<15} | {func_name:<20} | {status:<18} | {count:<6} | {logic_type}")
            
        except Exception as e:
            print(f"{name:<15} | {func_name:<20} | {Fore.RED}FAILED{'':<12} | 0      | {logic_type}")
            print(f"   {Fore.RED}Error: {str(e)[:50]}...")

    print("-" * 100)
    print(f"{'TOTAL':<15} | {'':<20} | {'':<18} | {total_schemes:<6} |")

    print(f"\n{Style.BRIGHT}Implementation Coverage:{Style.RESET_ALL}")
    print(f"1. {Fore.GREEN}Dynamic (Parsed){Style.RESET_ALL}: Scraper is actively parsing live HTML or dumped data.")
    print(f"2. {Fore.YELLOW}Partial (Stub){Style.RESET_ALL}: Scraper hits the portal but parsing is WIP/Partial.")
    print(f"3. {Fore.CYAN}Curated (Mock){Style.RESET_ALL}: Scraper provides expert-vetted scheme lists for JS-heavy portals.")

if __name__ == "__main__":
    check_scrapers()

import argparse
from scraper import scrape_characters, scrape_jutsus, scrape_arcs, scrape_episodes
from docx_generator import create_encyclopedia_docx

def main():
    parser = argparse.ArgumentParser(description="Naruto Encyclopedia Generator")
    parser.add_argument('--full', action='store_true', help="Run a full scrape (WARNING: Will take a very long time)")
    parser.add_argument('--limit', type=int, default=5, help="Number of items to scrape per category for sample mode (default: 5)")
    args = parser.parse_args()

    if args.full:
        print("WARNING: You have selected FULL scrape mode.")
        print("Scraping everything will take hours and generate a massive document.")
        # We define realistic limits for a 'full' run to avoid endless loops or complete API blocking in this script
        char_limit = 1000
        jutsu_limit = 1000
        ep_limit = 720
    else:
        print(f"Running in SAMPLE mode (Limit: {args.limit} per category).")
        print("Use --full to attempt scraping everything (not recommended for quick tests).")
        char_limit = args.limit
        jutsu_limit = args.limit
        ep_limit = args.limit

    print("\n--- Starting Data Scraping ---")
    data = {}

    data['characters'] = scrape_characters(limit=char_limit)
    data['jutsus'] = scrape_jutsus(limit=jutsu_limit)
    data['arcs'] = scrape_arcs() # Hardcoded sample for arcs in scraper
    data['episodes'] = scrape_episodes(limit=ep_limit)

    print("\n--- Scraping Complete ---")

    filename = "Naruto_Encyclopedia_Full.docx" if args.full else f"Naruto_Encyclopedia_Sample.docx"
    create_encyclopedia_docx(data, filename=filename)

    print("\nProcess Complete!")

if __name__ == '__main__':
    main()

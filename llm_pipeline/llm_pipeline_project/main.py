import logging
from config import MAX_TOKENS_PER_CHUNK
from ingestion import extract_text_from_file, extract_text_from_url
from preprocessing import clean_text, chunk_text
from llm_client import analyze_chunk_with_llm
from storage import save_to_json, save_to_csv, generate_summary_report

logger = logging.getLogger(__name__)

def process_source(source: str, source_type: str) -> list:
    """Processes a single source (URL or File) end-to-end."""
    logger.info(f"Processing {source_type}: {source}")
    results = []
    
    # 1. Ingest
    if source_type == 'file':
        raw_text = extract_text_from_file(source)
    elif source_type == 'url':
        raw_text = extract_text_from_url(source)
    else:
        logger.error("Invalid source type.")
        return results

    if not raw_text:
        logger.warning(f"Skipping {source} due to empty or failed extraction.")
        return results

    # 2. Preprocess & Chunk
    cleaned_text = clean_text(raw_text)
    chunks = chunk_text(cleaned_text, max_tokens=MAX_TOKENS_PER_CHUNK)

    # 3. LLM Extraction
    for i, chunk in enumerate(chunks):
        logger.info(f"Sending chunk {i+1}/{len(chunks)} from {source} to LLM...")
        try:
            extracted_data = analyze_chunk_with_llm(chunk)
            
            # Attach metadata
            extracted_data["source"] = source
            extracted_data["chunk_index"] = i + 1
            
            results.append(extracted_data)
        except Exception as e:
            # Catching absolute failures so the pipeline continues
            logger.error(f"Catastrophic failure processing chunk {i+1} from {source}: {e}")
            continue
            
    return results

def main():
    logger.info("Starting Data Pipeline...")
    
    # Inputs: A file and a list of URLs (as required by the assignment)
    # NOTE: To test this, make sure you have a 'sample.txt' in your directory!
    input_file = "sample.txt" 
    input_urls = [
        "[https://en.wikipedia.org/wiki/Artificial_intelligence](https://en.wikipedia.org/wiki/Artificial_intelligence)",
        "[https://this-is-a-broken-url-for-testing.com/bad](https://this-is-a-broken-url-for-testing.com/bad)" # Testing error handling
    ]
    
    all_results = []
    
    # Process the file
    try:
        file_results = process_source(input_file, 'file')
        all_results.extend(file_results)
    except Exception as e:
        logger.error(f"Failed processing file input: {e}")

    # Process URLs
    for url in input_urls:
        try:
            url_results = process_source(url, 'url')
            all_results.extend(url_results)
        except Exception as e:
            logger.error(f"Failed processing URL {url}: {e}")
            continue # Skip problematic input, log, and continue

    if not all_results:
        logger.error("No data was successfully processed. Exiting.")
        return

    # 4. Storage & Reporting
    logger.info("Saving results...")
    save_to_json(all_results, "output.json")
    save_to_csv(all_results, "output.csv")
    generate_summary_report(all_results, "summary_report.txt")
    
    logger.info("Pipeline executed successfully.")

if __name__ == "__main__":
    main()
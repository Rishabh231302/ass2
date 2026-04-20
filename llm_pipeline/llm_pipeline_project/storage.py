import json
import pandas as pd
import logging

logger = logging.getLogger(__name__)

def save_to_json(data: list, filepath: str = "output.json"):
    """Saves the structured list of dictionaries to a JSON file."""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
        logger.info(f"Successfully saved data to {filepath}")
    except Exception as e:
        logger.error(f"Failed to save JSON: {e}")

def save_to_csv(data: list, filepath: str = "output.csv"):
    """Flattens the dictionary slightly and saves to a CSV file."""
    try:
        # Flatten entities for CSV compatibility
        flattened_data = []
        for item in data:
            flat_item = item.copy()
            entities = flat_item.pop("entities", {})
            flat_item["entities_people"] = ", ".join(entities.get("people", []))
            flat_item["entities_places"] = ", ".join(entities.get("places", []))
            flat_item["entities_orgs"] = ", ".join(entities.get("organizations", []))
            flat_item["questions"] = " | ".join(flat_item.get("questions", []))
            flattened_data.append(flat_item)
            
        df = pd.DataFrame(flattened_data)
        df.to_csv(filepath, index=False)
        logger.info(f"Successfully saved data to {filepath}")
    except Exception as e:
        logger.error(f"Failed to save CSV: {e}")

def generate_summary_report(data: list, filepath: str = "summary_report.txt"):
    """Generates a plain text aggregation report."""
    try:
        total_chunks = len(data)
        sentiments = [item.get("sentiment", "neutral") for item in data]
        positive = sentiments.count("positive")
        negative = sentiments.count("negative")
        neutral = sentiments.count("neutral")
        
        all_people = set()
        for item in data:
             all_people.update(item.get("entities", {}).get("people", []))
             
        report = (
            f"--- Data Pipeline Summary Report ---\n"
            f"Total Document Chunks Processed: {total_chunks}\n"
            f"\n--- Sentiment Breakdown ---\n"
            f"Positive: {positive}\n"
            f"Negative: {negative}\n"
            f"Neutral: {neutral}\n"
            f"\n--- Unique Entities Identified (People subset) ---\n"
            f"{', '.join(list(all_people)[:10])}... (truncated)\n"
            f"\n--- Sample Generated Questions ---\n"
        )
        
        if data and data[0].get("questions"):
            for q in data[0]["questions"]:
                report += f"- {q}\n"
                
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        logger.info(f"Successfully generated summary report at {filepath}")
    except Exception as e:
         logger.error(f"Failed to generate summary report: {e}")
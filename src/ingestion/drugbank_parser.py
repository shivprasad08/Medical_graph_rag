import json
from lxml import etree
from src.utils.logger import get_logger

logger = get_logger(__name__)

class DrugBankParser:
    """Parses DrugBank XML dump to extract structured drug data."""

    def __init__(self):
        self.ns = {"db": "http://www.drugbank.ca"}

    def parse(self, xml_path: str) -> list[dict]:
        """
        Parse DrugBank XML and return a list of drug records.
        """
        logger.info(f"Parsing DrugBank XML from {xml_path}...")
        records = []
        try:
            context = etree.iterparse(xml_path, events=("end",), tag="{http://www.drugbank.ca}drug")
            for event, elem in context:
                try:
                    drug_record = self._extract_drug_data(elem)
                    if drug_record:
                        records.append(drug_record)
                except Exception as e:
                    logger.warning(f"Error extracting drug data: {e}")
                finally:
                    elem.clear()
                    while elem.getprevious() is not None:
                        del elem.getparent()[0]
        except Exception as e:
            logger.error(f"Failed to parse DrugBank XML: {e}")
            raise
        
        logger.info(f"Extracted {len(records)} drug records.")
        return records

    def _extract_drug_data(self, elem) -> dict:
        """Helper to extract data from a single drug element."""
        db_id = elem.findtext("db:drugbank-id[@primary='true']", namespaces=self.ns)
        name = elem.findtext("db:name", namespaces=self.ns)
        description = elem.findtext("db:description", namespaces=self.ns) or ""
        
        categories = [c.findtext("db:category", namespaces=self.ns) 
                      for c in elem.xpath("db:categories/db:category", namespaces=self.ns)]
        
        interactions = []
        for interact in elem.xpath("db:drug-interactions/db:drug-interaction", namespaces=self.ns):
            interactions.append({
                "drug": interact.findtext("db:name", namespaces=self.ns),
                "description": interact.findtext("db:description", namespaces=self.ns)
            })
            
        targets = []
        for target in elem.xpath("db:targets/db:target", namespaces=self.ns):
            polypeptide = target.find("db:polypeptide", namespaces=self.ns)
            if polypeptide is not None:
                gene_name = polypeptide.findtext("db:gene-name", namespaces=self.ns)
                if gene_name:
                    targets.append({
                        "gene": gene_name,
                        "action": target.findtext("db:actions/db:action", namespaces=self.ns) or "unknown"
                    })

        return {
            "drugbank_id": db_id,
            "name": name,
            "description": description,
            "categories": categories,
            "interactions": interactions,
            "targets": targets,
        }

    def save(self, records: list[dict], output_path: str):
        """Save records as JSON."""
        with open(output_path, "w") as f:
            json.dump(records, f, indent=4)
        logger.info(f"Saved DrugBank data to {output_path}")

"""
Patent Novelty Checker for Polymers
Searches across multiple patent databases to determine if a polymer is novel or already patented.

Usage:
    from novelty_checker import PatentNoveltyChecker
    checker = PatentNoveltyChecker()
    result = checker.check_novelty("CCO")
    print(result)
"""

import os
import json
import time
import requests
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors, DataStructs

# Configuration
LENS_API_KEY = os.getenv("LENS_API_KEY")
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID")
PUBCHEM_BASE = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
CHEMBL_BASE = "https://www.ebi.ac.uk/chembl/api/data"

@dataclass
class PatentHit:
    """Represents a patent match found during novelty search"""
    source: str
    patent_id: str
    title: str
    publication_date: str
    inventors: List[str]
    assignees: List[str]
    match_type: str  # "exact", "similar", "text"
    similarity: Optional[float] = None
    snippet: Optional[str] = None
    link: Optional[str] = None
    claims_mention: bool = False

@dataclass
class NoveltyResult:
    """Complete novelty check result"""
    input_smiles: str
    canonical_smiles: str
    inchikey: str
    iupac_name: str
    exact_matches: List[PatentHit]
    similar_matches: List[PatentHit]
    text_matches: List[PatentHit]
    novelty_score: float
    recommendation: str
    search_timestamp: datetime
    total_patents_found: int

class PatentNoveltyChecker:
    def __init__(self, lens_api_key: Optional[str] = None, gcp_project_id: Optional[str] = None):
        self.lens_api_key = lens_api_key or LENS_API_KEY
        self.gcp_project_id = gcp_project_id or GCP_PROJECT_ID
        self.similarity_threshold = 0.85
        
    def canonicalize_smiles(self, smiles: str) -> Dict[str, Any]:
        """Convert SMILES to canonical form and generate identifiers"""
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                raise ValueError("Invalid SMILES")
            
            Chem.SanitizeMol(mol)
            canonical_smiles = Chem.MolToSmiles(mol, isomericSmiles=True)
            
            # Generate InChI and InChIKey
            inchi = Chem.MolToInchi(mol)
            inchikey = Chem.InchiToInchiKey(inchi)
            
            # Generate Morgan fingerprint for similarity
            fingerprint = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)
            
            # Generate IUPAC name (simplified)
            try:
                iupac_name = rdMolDescriptors.CalcIUPACName(mol)
            except:
                iupac_name = "Unknown"
            
            return {
                "mol": mol,
                "canonical_smiles": canonical_smiles,
                "inchi": inchi,
                "inchikey": inchikey,
                "fingerprint": fingerprint,
                "iupac_name": iupac_name
            }
        except Exception as e:
            raise ValueError(f"Error canonicalizing SMILES: {e}")

    def search_lens_patents(self, query: str, max_results: int = 50) -> List[PatentHit]:
        """Search Lens.org patent database"""
        if not self.lens_api_key:
            return []
        
        try:
            headers = {"Authorization": f"Bearer {self.lens_api_key}"}
            payload = {
                "query": {
                    "query_string": {
                        "query": query,
                        "fields": ["title", "abstract", "claims", "description"]
                    }
                },
                "size": max_results,
                "sort": [{"publication_date": "desc"}]
            }
            
            response = requests.post(
                "https://api.lens.org/patent/search",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                return []
            
            data = response.json()
            hits = []
            
            for patent in data.get("data", []):
                hit = PatentHit(
                    source="Lens.org",
                    patent_id=patent.get("lens_id", ""),
                    title=patent.get("title", ""),
                    publication_date=patent.get("publication_date", ""),
                    inventors=patent.get("inventors", []),
                    assignees=patent.get("assignees", []),
                    match_type="text",
                    snippet=patent.get("abstract", "")[:200] + "...",
                    link=f"https://www.lens.org/lens/patent/{patent.get('lens_id', '')}"
                )
                hits.append(hit)
            
            return hits
            
        except Exception as e:
            print(f"Error searching Lens patents: {e}")
            return []

    def search_pubchem_patents(self, inchikey: str, smiles: str) -> List[PatentHit]:
        """Search PubChem for patent references"""
        try:
            # Search by InChIKey
            url = f"{PUBCHEM_BASE}/compound/inchikey/{inchikey}/cids/TXT"
            response = requests.get(url, timeout=15)
            
            if response.status_code != 200:
                return []
            
            cids = [int(x) for x in response.text.strip().splitlines() if x.strip().isdigit()]
            
            if not cids:
                return []
            
            # Get patent references for found compounds
            hits = []
            for cid in cids[:5]:  # Limit to first 5 compounds
                patent_url = f"{PUBCHEM_BASE}/compound/cid/{cid}/patents/JSON"
                patent_response = requests.get(patent_url, timeout=15)
                
                if patent_response.status_code == 200:
                    patent_data = patent_response.json()
                    for patent in patent_data.get("PatentTable", {}).get("Patents", []):
                        hit = PatentHit(
                            source="PubChem",
                            patent_id=patent.get("PatentNumber", ""),
                            title=patent.get("PatentTitle", ""),
                            publication_date=patent.get("PatentDate", ""),
                            inventors=[],
                            assignees=[patent.get("PatentAssignee", "")],
                            match_type="exact",
                            link=f"https://pubchem.ncbi.nlm.nih.gov/compound/{cid}"
                        )
                        hits.append(hit)
            
            return hits
            
        except Exception as e:
            print(f"Error searching PubChem patents: {e}")
            return []

    def search_chembl_patents(self, smiles: str) -> List[PatentHit]:
        """Search ChEMBL for patent references"""
        try:
            url = f"{CHEMBL_BASE}/molecule"
            params = {"smiles": smiles, "format": "json", "limit": 20}
            
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code != 200:
                return []
            
            data = response.json()
            hits = []
            
            for molecule in data.get("molecules", []):
                # Get patent references for this molecule
                chembl_id = molecule.get("molecule_chembl_id")
                if chembl_id:
                    patent_url = f"{CHEMBL_BASE}/molecule/{chembl_id}/patents"
                    patent_response = requests.get(patent_url, timeout=15)
                    
                    if patent_response.status_code == 200:
                        patent_data = patent_response.json()
                        for patent in patent_data.get("patents", []):
                            hit = PatentHit(
                                source="ChEMBL",
                                patent_id=patent.get("patent_number", ""),
                                title=patent.get("patent_title", ""),
                                publication_date=patent.get("patent_date", ""),
                                inventors=[],
                                assignees=[patent.get("patent_assignee", "")],
                                match_type="exact",
                                link=f"https://www.ebi.ac.uk/chembl/compound_report_card/{chembl_id}"
                            )
                            hits.append(hit)
            
            return hits
            
        except Exception as e:
            print(f"Error searching ChEMBL patents: {e}")
            return []

    def search_google_patents_bigquery(self, inchikey: str, smiles: str, iupac_name: str) -> List[PatentHit]:
        """Search Google Patents via BigQuery (requires GCP setup)"""
        if not self.gcp_project_id:
            return []
        
        try:
            from google.cloud import bigquery
            
            client = bigquery.Client(project=self.gcp_project_id)
            
            # Search for InChIKey, SMILES, or IUPAC name in patent text
            query = f"""
            SELECT
                publication_number,
                title,
                publication_date,
                abstract,
                claims,
                inventors,
                assignees
            FROM `patents-public-data.patents.publications`
            WHERE 
                LOWER(abstract) LIKE '%{inchikey.lower()}%' OR
                LOWER(claims) LIKE '%{inchikey.lower()}%' OR
                LOWER(abstract) LIKE '%{smiles.lower()}%' OR
                LOWER(claims) LIKE '%{smiles.lower()}%' OR
                LOWER(abstract) LIKE '%{iupac_name.lower()}%' OR
                LOWER(claims) LIKE '%{iupac_name.lower()}%'
            LIMIT 50
            """
            
            query_job = client.query(query)
            results = query_job.result()
            
            hits = []
            for row in results:
                hit = PatentHit(
                    source="Google Patents",
                    patent_id=row.publication_number,
                    title=row.title,
                    publication_date=str(row.publication_date),
                    inventors=row.inventors or [],
                    assignees=row.assignees or [],
                    match_type="text",
                    snippet=row.abstract[:200] + "..." if row.abstract else "",
                    link=f"https://patents.google.com/patent/{row.publication_number}"
                )
                hits.append(hit)
            
            return hits
            
        except ImportError:
            print("Google Cloud BigQuery not available. Install google-cloud-bigquery")
            return []
        except Exception as e:
            print(f"Error searching Google Patents: {e}")
            return []

    def calculate_similarity(self, mol1: Chem.Mol, mol2: Chem.Mol) -> float:
        """Calculate Tanimoto similarity between two molecules"""
        try:
            fp1 = AllChem.GetMorganFingerprintAsBitVect(mol1, 2, nBits=2048)
            fp2 = AllChem.GetMorganFingerprintAsBitVect(mol2, 2, nBits=2048)
            return DataStructs.TanimotoSimilarity(fp1, fp2)
        except:
            return 0.0

    def calculate_novelty_score(self, exact_matches: List[PatentHit], 
                               similar_matches: List[PatentHit], 
                               text_matches: List[PatentHit]) -> Tuple[float, str]:
        """Calculate novelty score and recommendation"""
        
        # Scoring weights
        exact_weight = 0.8
        similar_weight = 0.4
        text_weight = 0.2
        
        # Calculate weighted score
        exact_score = len(exact_matches) * exact_weight
        similar_score = len(similar_matches) * similar_weight
        text_score = len(text_matches) * text_weight
        
        total_score = exact_score + similar_score + text_score
        
        # Normalize to 0-1 scale (higher = more novel)
        max_possible_score = 10 * exact_weight + 20 * similar_weight + 30 * text_weight
        novelty_score = max(0.0, 1.0 - (total_score / max_possible_score))
        
        # Generate recommendation
        if novelty_score >= 0.8:
            recommendation = "HIGHLY NOVEL - Strong candidate for patent filing"
        elif novelty_score >= 0.6:
            recommendation = "LIKELY NOVEL - Consider patent filing with thorough prior art search"
        elif novelty_score >= 0.4:
            recommendation = "POTENTIALLY NOVEL - Requires detailed patent attorney review"
        elif novelty_score >= 0.2:
            recommendation = "LIKELY KNOWN - Multiple patent references found"
        else:
            recommendation = "KNOWN - Extensive patent coverage detected"
        
        return novelty_score, recommendation

    def check_novelty(self, smiles: str) -> NoveltyResult:
        """Main function to check patent novelty of a polymer"""
        
        # Canonicalize input
        canonical_data = self.canonicalize_smiles(smiles)
        
        # Search across different databases
        exact_matches = []
        similar_matches = []
        text_matches = []
        
        # 1. Search PubChem for exact matches
        pubchem_hits = self.search_pubchem_patents(
            canonical_data["inchikey"], 
            canonical_data["canonical_smiles"]
        )
        exact_matches.extend(pubchem_hits)
        
        # 2. Search ChEMBL for exact matches
        chembl_hits = self.search_chembl_patents(canonical_data["canonical_smiles"])
        exact_matches.extend(chembl_hits)
        
        # 3. Search Lens.org for text matches
        lens_query = f'"{canonical_data["inchikey"]}" OR "{canonical_data["canonical_smiles"]}" OR "{canonical_data["iupac_name"]}"'
        lens_hits = self.search_lens_patents(lens_query)
        text_matches.extend(lens_hits)
        
        # 4. Search Google Patents (if BigQuery available)
        google_hits = self.search_google_patents_bigquery(
            canonical_data["inchikey"],
            canonical_data["canonical_smiles"],
            canonical_data["iupac_name"]
        )
        text_matches.extend(google_hits)
        
        # 5. Calculate similarity for text matches (if we have molecular data)
        for hit in text_matches:
            if hasattr(hit, 'smiles') and hit.smiles:
                try:
                    hit_mol = Chem.MolFromSmiles(hit.smiles)
                    if hit_mol:
                        similarity = self.calculate_similarity(
                            canonical_data["mol"], 
                            hit_mol
                        )
                        if similarity >= self.similarity_threshold:
                            hit.match_type = "similar"
                            hit.similarity = similarity
                            similar_matches.append(hit)
                            text_matches.remove(hit)
                except:
                    pass
        
        # Calculate novelty score
        novelty_score, recommendation = self.calculate_novelty_score(
            exact_matches, similar_matches, text_matches
        )
        
        # Create result
        result = NoveltyResult(
            input_smiles=smiles,
            canonical_smiles=canonical_data["canonical_smiles"],
            inchikey=canonical_data["inchikey"],
            iupac_name=canonical_data["iupac_name"],
            exact_matches=exact_matches,
            similar_matches=similar_matches,
            text_matches=text_matches,
            novelty_score=novelty_score,
            recommendation=recommendation,
            search_timestamp=datetime.now(),
            total_patents_found=len(exact_matches) + len(similar_matches) + len(text_matches)
        )
        
        return result

    def save_novelty_result(self, result: NoveltyResult, filename: str = None) -> str:
        """Save novelty check result to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"novelty_check_{result.inchikey}_{timestamp}.json"
        
        # Convert to dict for JSON serialization
        result_dict = {
            "input_smiles": result.input_smiles,
            "canonical_smiles": result.canonical_smiles,
            "inchikey": result.inchikey,
            "iupac_name": result.iupac_name,
            "exact_matches": [
                {
                    "source": hit.source,
                    "patent_id": hit.patent_id,
                    "title": hit.title,
                    "publication_date": hit.publication_date,
                    "inventors": hit.inventors,
                    "assignees": hit.assignees,
                    "match_type": hit.match_type,
                    "similarity": hit.similarity,
                    "snippet": hit.snippet,
                    "link": hit.link,
                    "claims_mention": hit.claims_mention
                }
                for hit in result.exact_matches
            ],
            "similar_matches": [
                {
                    "source": hit.source,
                    "patent_id": hit.patent_id,
                    "title": hit.title,
                    "publication_date": hit.publication_date,
                    "inventors": hit.inventors,
                    "assignees": hit.assignees,
                    "match_type": hit.match_type,
                    "similarity": hit.similarity,
                    "snippet": hit.snippet,
                    "link": hit.link,
                    "claims_mention": hit.claims_mention
                }
                for hit in result.similar_matches
            ],
            "text_matches": [
                {
                    "source": hit.source,
                    "patent_id": hit.patent_id,
                    "title": hit.title,
                    "publication_date": hit.publication_date,
                    "inventors": hit.inventors,
                    "assignees": hit.assignees,
                    "match_type": hit.match_type,
                    "similarity": hit.similarity,
                    "snippet": hit.snippet,
                    "link": hit.link,
                    "claims_mention": hit.claims_mention
                }
                for hit in result.text_matches
            ],
            "novelty_score": result.novelty_score,
            "recommendation": result.recommendation,
            "search_timestamp": result.search_timestamp.isoformat(),
            "total_patents_found": result.total_patents_found
        }
        
        with open(filename, 'w') as f:
            json.dump(result_dict, f, indent=2)
        
        return filename

# Example usage
if __name__ == "__main__":
    checker = PatentNoveltyChecker()
    
    # Test with a sample polymer SMILES
    test_smiles = "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O"
    
    print(f"Checking novelty for: {test_smiles}")
    result = checker.check_novelty(test_smiles)
    
    print(f"\nNovelty Score: {result.novelty_score:.2f}")
    print(f"Recommendation: {result.recommendation}")
    print(f"Total Patents Found: {result.total_patents_found}")
    print(f"Exact Matches: {len(result.exact_matches)}")
    print(f"Similar Matches: {len(result.similar_matches)}")
    print(f"Text Matches: {len(result.text_matches)}")
    
    # Save result
    filename = checker.save_novelty_result(result)
    print(f"\nResults saved to: {filename}")

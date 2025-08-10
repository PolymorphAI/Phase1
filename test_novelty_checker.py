#!/usr/bin/env python3
"""
Test script for the Patent Novelty Checker
Demonstrates how to use the novelty checker to determine if polymers are novel.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from backend.utils.novelty_checker import PatentNoveltyChecker

def test_novelty_checker():
    """Test the novelty checker with sample polymers"""
    
    print("🔬 Patent Novelty Checker Test")
    print("=" * 50)
    
    # Initialize the novelty checker
    checker = PatentNoveltyChecker()
    
    # Test polymers (some common, some potentially novel)
    test_polymers = [
        {
            "name": "Polyethylene Glycol (PEG)",
            "smiles": "CCO",
            "description": "Common polymer, likely patented"
        },
        {
            "name": "Polylactic Acid (PLA)",
            "smiles": "CC(=O)O",
            "description": "Common biodegradable polymer"
        },
        {
            "name": "Complex Novel Polymer",
            "smiles": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
            "description": "Potentially novel structure"
        },
        {
            "name": "Simple Alcohol",
            "smiles": "CCO",
            "description": "Very common compound"
        }
    ]
    
    for i, polymer in enumerate(test_polymers, 1):
        print(f"\n🧪 Test {i}: {polymer['name']}")
        print(f"SMILES: {polymer['smiles']}")
        print(f"Description: {polymer['description']}")
        print("-" * 40)
        
        try:
            # Perform novelty check
            result = checker.check_novelty(polymer['smiles'])
            
            # Display results
            print(f"📊 Novelty Score: {result.novelty_score:.2f}")
            print(f"💡 Recommendation: {result.recommendation}")
            print(f"🔍 Total Patents Found: {result.total_patents_found}")
            print(f"📋 Exact Matches: {len(result.exact_matches)}")
            print(f"🔗 Similar Matches: {len(result.similar_matches)}")
            print(f"📄 Text Matches: {len(result.text_matches)}")
            
            # Show some patent details if found
            if result.exact_matches:
                print("\n📜 Exact Patent Matches:")
                for hit in result.exact_matches[:3]:  # Show first 3
                    print(f"  • {hit.source}: {hit.title}")
                    print(f"    Patent ID: {hit.patent_id}")
                    print(f"    Date: {hit.publication_date}")
                    if hit.link:
                        print(f"    Link: {hit.link}")
                    print()
            
            if result.similar_matches:
                print("🔗 Similar Patent Matches:")
                for hit in result.similar_matches[:3]:  # Show first 3
                    print(f"  • {hit.source}: {hit.title}")
                    print(f"    Similarity: {hit.similarity:.2f}")
                    print(f"    Patent ID: {hit.patent_id}")
                    if hit.link:
                        print(f"    Link: {hit.link}")
                    print()
            
            # Save detailed results
            filename = checker.save_novelty_result(result)
            print(f"💾 Detailed results saved to: {filename}")
            
        except Exception as e:
            print(f"❌ Error checking novelty: {e}")
        
        print("=" * 50)

def test_api_integration():
    """Test the API endpoints"""
    print("\n🌐 API Integration Test")
    print("=" * 50)
    
    import requests
    import json
    
    # Test API endpoints
    base_url = "http://localhost:8000/api"
    
    # Test novelty check endpoint
    print("Testing /novelty-check endpoint...")
    try:
        response = requests.post(
            f"{base_url}/novelty-check",
            json={"smiles": "CCO"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Novelty check successful")
            print(f"   Novelty Score: {data['novelty_score']:.2f}")
            print(f"   Recommendation: {data['recommendation']}")
            print(f"   Total Patents: {data['total_patents_found']}")
        else:
            print(f"❌ API error: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure the backend server is running.")
    except Exception as e:
        print(f"❌ Error testing API: {e}")
    
    # Test generate with novelty check
    print("\nTesting /generate-with-novelty-check endpoint...")
    try:
        response = requests.post(
            f"{base_url}/generate-with-novelty-check",
            json={
                "domain": "agriculture",
                "trigger_condition": "pH < 5"
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Generation with novelty check successful")
            print(f"   Generated SMILES: {data['polymer']['smiles']}")
            print(f"   Novelty Score: {data['novelty_analysis']['novelty_score']:.2f}")
            print(f"   Recommendation: {data['novelty_analysis']['recommendation']}")
        else:
            print(f"❌ API error: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure the backend server is running.")
    except Exception as e:
        print(f"❌ Error testing API: {e}")

if __name__ == "__main__":
    print("🚀 Starting Patent Novelty Checker Tests")
    print("=" * 60)
    
    # Test the novelty checker directly
    test_novelty_checker()
    
    # Test API integration
    test_api_integration()
    
    print("\n✅ All tests completed!")
    print("\n📝 Next Steps:")
    print("1. Set up API keys for Lens.org and Google Cloud BigQuery for full functionality")
    print("2. Run the backend server: uvicorn backend.main:app --reload")
    print("3. Test the API endpoints with your frontend")
    print("4. Consider implementing caching for better performance")

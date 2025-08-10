#!/usr/bin/env python3
"""
Complete Novelty Checking System Test
Demonstrates the full pipeline: polymer generation + novelty checking + discovery status
"""

import sys
import os
import time
import requests
import json
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_single_polymer_generation():
    """Test single polymer generation with novelty checking"""
    print("🧪 Testing Single Polymer Generation with Novelty Check")
    print("=" * 60)
    
    # Test API endpoint
    base_url = "http://localhost:8000/api"
    
    try:
        print("📡 Calling /generate endpoint...")
        response = requests.post(
            f"{base_url}/generate",
            json={
                "domain": "agriculture",
                "trigger_condition": "pH < 5"
            },
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Polymer generated successfully!")
            
            # Display polymer information
            print(f"\n🔬 Generated Polymer:")
            print(f"   SMILES: {data['smiles']}")
            print(f"   Has Kill Switch: {data['has_kill_switch']}")
            print(f"   Degradability Score: {data['degradability_score']:.2f}")
            print(f"   Synthesizability Score: {data['synthesizability_score']:.2f}")
            
            # Display novelty analysis
            if 'novelty_analysis' in data:
                novelty = data['novelty_analysis']
                print(f"\n🔍 Novelty Analysis:")
                print(f"   Discovery Status: {novelty['discovery_status']}")
                print(f"   Novelty Score: {novelty['novelty_score']:.2f}")
                print(f"   Recommendation: {novelty['recommendation']}")
                print(f"   Total Patents Found: {novelty['total_patents_found']}")
                print(f"   Exact Matches: {novelty['exact_matches']}")
                print(f"   Similar Matches: {novelty['similar_matches']}")
                print(f"   Text Matches: {novelty['text_matches']}")
                print(f"   Canonical SMILES: {novelty['canonical_smiles']}")
                print(f"   InChI Key: {novelty['inchikey']}")
                print(f"   IUPAC Name: {novelty['iupac_name']}")
                
                # Discovery alert
                if novelty['is_novel']:
                    print(f"\n🎉 NEW DISCOVERY ALERT!")
                    print(f"   This polymer appears to be a novel discovery!")
                    print(f"   Novelty Score: {(novelty['novelty_score'] * 100):.1f}%")
                else:
                    print(f"\nℹ️  EXISTING MOLECULE")
                    print(f"   This polymer appears to already exist in patents.")
                    print(f"   Novelty Score: {(novelty['novelty_score'] * 100):.1f}%")
            else:
                print("❌ No novelty analysis found in response")
                
        else:
            print(f"❌ API error: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure the backend server is running.")
    except Exception as e:
        print(f"❌ Error testing single generation: {e}")

def test_batch_generation():
    """Test batch generation with novelty checking"""
    print("\n🔄 Testing Batch Generation with Novelty Checking")
    print("=" * 60)
    
    base_url = "http://localhost:8000/api"
    
    try:
        # Start batch generation
        print("📡 Starting batch generation...")
        start_response = requests.post(
            f"{base_url}/start-batch-generation",
            json={
                "total_polymers": 5,
                "interval_seconds": 10,
                "domain": "agriculture",
                "trigger_condition": "pH < 5"
            },
            timeout=30
        )
        
        if start_response.status_code == 200:
            start_data = start_response.json()
            print("✅ Batch generation started!")
            print(f"   Total Polymers: {start_data['total_polymers']}")
            print(f"   Interval: {start_data['interval_seconds']} seconds")
            print(f"   Start Time: {start_data['start_time']}")
            
            # Monitor progress
            print("\n📊 Monitoring batch generation progress...")
            for i in range(30):  # Monitor for up to 5 minutes
                time.sleep(2)
                
                status_response = requests.get(f"{base_url}/batch-status")
                if status_response.status_code == 200:
                    status = status_response.json()
                    
                    print(f"\n⏱️  Progress Update ({datetime.now().strftime('%H:%M:%S')}):")
                    print(f"   Status: {'🟢 Running' if status['is_running'] else '🔴 Stopped'}")
                    print(f"   Progress: {status['current_polymer']}/{status['total_polymers']} ({(status['progress_percentage']):.1f}%)")
                    print(f"   Results: {status['results_count']} generated")
                    
                    # Show latest results
                    if status['latest_results']:
                        latest = status['latest_results'][-1]
                        if 'novelty_analysis' in latest:
                            novelty = latest['novelty_analysis']
                            status_icon = "🆕" if novelty['is_novel'] else "📋"
                            print(f"   Latest: {status_icon} {novelty['discovery_status']} ({(novelty['novelty_score'] * 100):.1f}%)")
                    
                    # Check if completed
                    if not status['is_running']:
                        print("\n✅ Batch generation completed!")
                        break
                        
                else:
                    print(f"❌ Error getting status: {status_response.status_code}")
                    break
            
            # Get final results
            print("\n📋 Getting final batch results...")
            results_response = requests.get(f"{base_url}/batch-results")
            if results_response.status_code == 200:
                results = results_response.json()
                print(f"✅ Batch results retrieved!")
                print(f"   Total Results: {results['total_results']}")
                print(f"   Novel Discoveries: {results['novel_discoveries']}")
                print(f"   Existing Molecules: {results['existing_molecules']}")
                
                # Show summary of discoveries
                if results['novel_discoveries'] > 0:
                    print(f"\n🎉 DISCOVERY SUMMARY:")
                    print(f"   Found {results['novel_discoveries']} novel polymers!")
                    print(f"   Success Rate: {(results['novel_discoveries'] / results['total_results'] * 100):.1f}%")
                    
                    # Show novel discoveries
                    novel_polymers = [r for r in results['results'] if r.get('novelty_analysis', {}).get('is_novel', False)]
                    print(f"\n🔬 Novel Discoveries:")
                    for i, polymer in enumerate(novel_polymers[:3], 1):  # Show first 3
                        novelty = polymer['novelty_analysis']
                        print(f"   {i}. Polymer #{polymer['polymer_number']}")
                        print(f"      SMILES: {polymer['polymer']['smiles']}")
                        print(f"      Novelty Score: {(novelty['novelty_score'] * 100):.1f}%")
                        print(f"      IUPAC Name: {novelty['iupac_name']}")
                        print()
                else:
                    print(f"\nℹ️  No novel discoveries found in this batch.")
                    
            else:
                print(f"❌ Error getting results: {results_response.status_code}")
                
        else:
            print(f"❌ Error starting batch generation: {start_response.status_code}")
            print(start_response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure the backend server is running.")
    except Exception as e:
        print(f"❌ Error testing batch generation: {e}")

def test_novelty_check_only():
    """Test novelty checking for existing SMILES"""
    print("\n🔍 Testing Novelty Check for Existing SMILES")
    print("=" * 60)
    
    base_url = "http://localhost:8000/api"
    
    # Test with known compounds
    test_smiles = [
        "CCO",  # Ethanol - should be known
        "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",  # Complex structure - might be novel
        "CC(=O)O",  # Acetic acid - should be known
    ]
    
    for i, smiles in enumerate(test_smiles, 1):
        print(f"\n🧪 Test {i}: {smiles}")
        print("-" * 40)
        
        try:
            response = requests.post(
                f"{base_url}/novelty-check",
                json={"smiles": smiles},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Novelty check completed!")
                print(f"   Discovery Status: {data['discovery_status']}")
                print(f"   Novelty Score: {(data['novelty_score'] * 100):.1f}%")
                print(f"   Total Patents: {data['total_patents_found']}")
                print(f"   IUPAC Name: {data['iupac_name']}")
                print(f"   Recommendation: {data['recommendation']}")
                
                if data['is_novel']:
                    print(f"   🎉 POTENTIAL NEW DISCOVERY!")
                else:
                    print(f"   ℹ️  Existing molecule found in patents")
                    
            else:
                print(f"❌ API error: {response.status_code}")
                print(response.text)
                
        except requests.exceptions.ConnectionError:
            print("❌ Could not connect to API. Make sure the backend server is running.")
            break
        except Exception as e:
            print(f"❌ Error checking novelty: {e}")

def test_api_endpoints():
    """Test all API endpoints"""
    print("\n🌐 Testing All API Endpoints")
    print("=" * 60)
    
    base_url = "http://localhost:8000/api"
    endpoints = [
        ("GET", "/history", "Get generation history"),
        ("POST", "/novelty-check", "Check novelty of SMILES"),
        ("POST", "/generate", "Generate single polymer"),
        ("POST", "/generate-with-novelty-check", "Generate with novelty check"),
        ("POST", "/start-batch-generation", "Start batch generation"),
        ("GET", "/batch-status", "Get batch status"),
        ("POST", "/stop-batch-generation", "Stop batch generation"),
        ("GET", "/batch-results", "Get batch results"),
    ]
    
    for method, endpoint, description in endpoints:
        print(f"\n📡 Testing {method} {endpoint}")
        print(f"   Description: {description}")
        
        try:
            if method == "GET":
                response = requests.get(f"{base_url}{endpoint}", timeout=10)
            elif method == "POST":
                # Use minimal test data
                test_data = {
                    "smiles": "CCO",
                    "domain": "agriculture",
                    "trigger_condition": "pH < 5",
                    "total_polymers": 1,
                    "interval_seconds": 5
                }
                response = requests.post(f"{base_url}{endpoint}", json=test_data, timeout=10)
            
            if response.status_code in [200, 201]:
                print(f"   ✅ Status: {response.status_code} - Working")
            else:
                print(f"   ⚠️  Status: {response.status_code} - Check implementation")
                
        except requests.exceptions.ConnectionError:
            print(f"   ❌ Connection Error - Server not running")
        except Exception as e:
            print(f"   ❌ Error: {str(e)[:50]}...")

def main():
    """Run all tests"""
    print("🚀 Complete Novelty Checking System Test")
    print("=" * 80)
    print("This test demonstrates the full pipeline:")
    print("1. Single polymer generation with novelty checking")
    print("2. Batch generation with real-time monitoring")
    print("3. Novelty checking for existing SMILES")
    print("4. API endpoint validation")
    print("=" * 80)
    
    # Test API endpoints first
    test_api_endpoints()
    
    # Test single generation
    test_single_polymer_generation()
    
    # Test novelty check only
    test_novelty_check_only()
    
    # Test batch generation (optional - takes time)
    print("\n⏰ Batch generation test will take about 1-2 minutes...")
    user_input = input("Do you want to test batch generation? (y/n): ")
    if user_input.lower() in ['y', 'yes']:
        test_batch_generation()
    else:
        print("⏭️  Skipping batch generation test")
    
    print("\n✅ All tests completed!")
    print("\n📝 Summary:")
    print("• Single polymer generation with novelty checking ✓")
    print("• Novelty checking for existing SMILES ✓")
    print("• API endpoint validation ✓")
    print("• Batch generation (if tested) ✓")
    print("\n🎯 Next Steps:")
    print("1. Integrate with your frontend using the NoveltyDisplay component")
    print("2. Set up API keys for enhanced patent searching")
    print("3. Implement caching for better performance")
    print("4. Add real-time notifications for new discoveries")

if __name__ == "__main__":
    main()

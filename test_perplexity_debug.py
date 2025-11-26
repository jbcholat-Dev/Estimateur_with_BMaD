#!/usr/bin/env python3
"""Debug script pour tester la réponse Perplexity"""
import asyncio
import httpx
import json
from src.utils.config import Config

async def debug_perplexity():
    client = httpx.AsyncClient(
        headers={'Authorization': f'Bearer {Config.PERPLEXITY_API_KEY}'},
        timeout=120.0  # 2 minutes timeout
    )
    
    # Prompt simple et direct
    prompt = """Liste 5 appartements ou maisons en vente à Thonon-les-Bains (74200) entre 200000 et 500000 euros.

Réponds UNIQUEMENT avec ce format JSON:
{"properties": [{"address": "...", "price": 0, "surface": 0, "rooms": 0, "property_type": "...", "description": "..."}]}"""

    print("[INFO] Appel API Perplexity (timeout 120s)...")
    try:
        response = await client.post(
            'https://api.perplexity.ai/chat/completions',
            json={
                'model': 'sonar',
                'messages': [{'role': 'user', 'content': prompt}],
                'temperature': 0.1,
            },
            timeout=120.0,
        )
        
        print(f"[INFO] Status: {response.status_code}")
        data = response.json()
        content = data['choices'][0]['message']['content']
        
        print('=== RAW RESPONSE ===')
        print(content[:3000])
        print('=== END ===')
        
        # Essayer de parser le JSON
        print('\n=== PARSING TEST ===')
        try:
            parsed = json.loads(content)
            print(f"[OK] JSON valide!")
            if isinstance(parsed, dict) and 'properties' in parsed:
                print(f"[OK] {len(parsed['properties'])} biens trouvés")
                for i, p in enumerate(parsed['properties'][:5]):
                    print(f"  [{i+1}] {p.get('address', 'N/A')} - {p.get('price', 'N/A')}€")
        except json.JSONDecodeError as e:
            print(f"[WARNING] JSON pas direct, extraction...")
            import re
            # Chercher JSON dans markdown code block
            match = re.search(r'```(?:json)?\s*([\s\S]*?)```', content)
            if match:
                try:
                    extracted = json.loads(match.group(1))
                    print(f"[OK] JSON extrait du code block!")
                    if 'properties' in extracted:
                        print(f"[OK] {len(extracted['properties'])} biens")
                except:
                    pass
            # Sinon chercher directement
            match = re.search(r'\{[\s\S]*"properties"[\s\S]*\}', content)
            if match:
                try:
                    extracted = json.loads(match.group())
                    print(f"[OK] JSON extrait! {len(extracted.get('properties', []))} biens")
                except:
                    print("[ERROR] Impossible d'extraire JSON valide")
                    
    except httpx.ReadTimeout:
        print("[ERROR] Timeout - la requête a pris plus de 120s")
    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {e}")
    
    await client.aclose()

if __name__ == "__main__":
    asyncio.run(debug_perplexity())

#!/usr/bin/env python3
"""
Script helper pour ouvrir un navigateur dans un processus séparé.
Ce script est appelé par main.py pour éviter les conflits avec asyncio/FastAPI.
"""

import sys
import json
from bot_engine import LBCPoster

def main():
    if len(sys.argv) < 2:
        print("Usage: open_browser_helper.py <account_json> [destination_url]")
        sys.exit(1)
    
    # Récupérer les arguments
    account_json = sys.argv[1]
    destination_url = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Parser le compte
    account = json.loads(account_json)
    
    print(f"[Helper] Démarrage pour {account['email']}")
    print(f"[Helper] URL: {destination_url or 'Messagerie par défaut'}")
    
    # Créer le poster et ouvrir
    try:
        poster = LBCPoster(account=account)
        result = poster.open_only(destination_url=destination_url)
        print(f"[Helper] Terminé: {result}")
    except Exception as e:
        print(f"[Helper] ERREUR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

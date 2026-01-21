import poplib
import getpass
import ssl

print("--- TEST CONNEXION VIA POP3 (Pour vérifier le mot de passe) ---")
EMAIL = input("Entrez votre email : ").strip()
PASSWORD = input("Entrez votre Mot de Passe d'Application : ").strip()

print("\nTentative de connexion POP3 (port 995)...")

try:
    # Connexion POP3 SSL
    pop_server = poplib.POP3_SSL('outlook.office365.com', 995)
    
    # Message de bienvenue du serveur
    print(f"Serveur Hello: {pop_server.getwelcome()}")
    
    # Authentification
    pop_server.user(EMAIL)
    pop_server.pass_(PASSWORD)
    
    print("\n✅ AUTHENTIFICATION POP3 RÉUSSIE !")
    print("Conclusion : Votre email et mot de passe sont PARFAITS.")
    print("Le problème vient donc spécifiquement du protocole IMAP qui doit être bloqué ou lent à s'activer.")
    
    # Statut
    count, size = pop_server.stat()
    print(f"Nombre de messages : {count}")
    
    pop_server.quit()
    
except Exception as e:
    print(f"\n❌ ÉCHEC POP3 : {e}")
    print("Conclusion : Si POP3 échoue aussi, le mot de passe est rejeté par tout le système (ou le compte est bloqué pour les apps).")

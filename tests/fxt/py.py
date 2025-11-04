# Crée ce fichier avec Python pour forcer l'encodage Latin-1
content = """[
  {
    "review_id": "1",
    "review_text": "Très bon produit avec des caractères spéciaux : é è à ç"
  }
]"""

with open("latin1_reviews.json", 'w', encoding='latin-1') as f:
    f.write(content)
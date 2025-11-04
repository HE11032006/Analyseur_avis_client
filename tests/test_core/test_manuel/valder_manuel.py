from src.core.analyseur_sentiment.vader_analyzer import VADERAnalyzer

analyzer = VADERAnalyzer()

# Texte positif
result = analyzer.analyze("This is absolutely amazing!", "en")
print(result['sentiment'])  # 'POSITIF'
print(result['score'])      # 0.8633

# Texte négatif
result = analyzer.analyze("This is terrible and awful", "en")
print(result['sentiment'])  # 'NÉGATIF'
print(result['score'])      # -0.8633


# Vérifier disponibilité
if analyzer.is_available():
    print("VADER prêt à l'emploi")

"""
CLI Utilities
*************

Utilitaires pour l'interface ligne de commande.

Fonctionnalités :
- Affichage coloré
- Progress bar
- Formatage des résultats
- Bannière

"""

import sys
from typing import Optional
from colorama import Fore, Back, Style, init

# Initialise colorama (pour Windows)
init(autoreset=True)



# COULEURS ET STYLES


class Colors:
    """Codes couleur pour terminal"""
    SUCCESS = Fore.GREEN
    ERROR = Fore.RED
    WARNING = Fore.YELLOW
    INFO = Fore.CYAN
    HIGHLIGHT = Fore.MAGENTA
    BOLD = Style.BRIGHT
    RESET = Style.RESET_ALL



# FONCTIONS D'AFFICHAGE


def print_banner():
    """Affiche la bannière du programme"""
    banner = f"""
{Colors.HIGHLIGHT}{Style.BRIGHT}
╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║             **  SENTIMENT ANALYSIS ENGINE  **                     ║
║                                                                   ║
║              Analyse de sentiment multilingue                     ║
║              Français & Anglais                                   ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝
{Colors.RESET}
    """
    print(banner)


def print_success(message: str):
    """Affiche un message de succès"""
    print(f"{Colors.SUCCESS}✓ {message}{Colors.RESET}")


def print_error(message: str):
    """Affiche un message d'erreur"""
    print(f"{Colors.ERROR}✗ {message}{Colors.RESET}", file=sys.stderr)


def print_warning(message: str):
    """Affiche un avertissement"""
    print(f"{Colors.WARNING}⚠ {message}{Colors.RESET}")


def print_info(message: str):
    """Affiche une information"""
    print(f"{Colors.INFO}ℹ {message}{Colors.RESET}")


def print_step(step_number: int, total_steps: int, description: str):
    """Affiche une étape du pipeline"""
    print(f"\n{Colors.BOLD}[{step_number}/{total_steps}] {description}{Colors.RESET}")
    print("─" * 70)


def print_progress_bar(
    iteration: int,
    total: int,
    prefix: str = '',
    suffix: str = '',
    length: int = 50,
    fill: str = '█'
):
    
    percent = f"{100 * (iteration / float(total)):.1f}"
    filled_length = int(length * iteration // total)
    bar = fill * filled_length + '░' * (length - filled_length)
    
    print(f'\r{prefix} |{Colors.SUCCESS}{bar}{Colors.RESET}| {percent}% {suffix}', end='')
    
    if iteration == total:
        print()  # Nouvelle ligne à la fin


def print_summary_table(summary: dict):
   
    print(f"\n{Colors.BOLD}{'═' * 70}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.HIGHLIGHT}  RÉSULTATS DE L'ANALYSE{Colors.RESET}")
    print(f"{Colors.BOLD}{'═' * 70}{Colors.RESET}\n")
    
    # Métadonnées
    metadata = summary.get('metadata', {})
    total = metadata.get('total_reviews', 0)
    
    print(f"{Colors.INFO} Total reviews analysées :{Colors.RESET} {Colors.BOLD}{total}{Colors.RESET}")
    
    # Distribution
    print(f"\n{Colors.BOLD}Distribution des sentiments :{Colors.RESET}")
    dist = summary.get('sentiment_distribution', {})
    
    positive = dist.get('positive', {})
    negative = dist.get('negative', {})
    neutral = dist.get('neutral', {})
    
    print(f"  {Colors.SUCCESS}• Positifs :{Colors.RESET} {positive.get('count', 0):3d} ({positive.get('percentage', 0):5.1f}%)")
    print(f"  {Colors.ERROR}• Négatifs :{Colors.RESET} {negative.get('count', 0):3d} ({negative.get('percentage', 0):5.1f}%)")
    print(f"  {Colors.WARNING}• Neutres  :{Colors.RESET} {neutral.get('count', 0):3d} ({neutral.get('percentage', 0):5.1f}%)")
    
    # Scores moyens
    print(f"\n{Colors.BOLD}Scores moyens :{Colors.RESET}")
    scores = summary.get('average_scores', {})
    
    print(f"  • Global    : {scores.get('overall', 0):+.4f}")
    print(f"  • Positifs  : {scores.get('positive_avg', 0):+.4f}")
    print(f"  • Négatifs  : {scores.get('negative_avg', 0):+.4f}")
    print(f"  • Neutres   : {scores.get('neutral_avg', 0):+.4f}")
    
    # Confiance
    confidence = summary.get('average_confidence', 0)
    print(f"\n{Colors.BOLD}Confiance moyenne :{Colors.RESET} {confidence:.1%}")
    
    print(f"\n{Colors.BOLD}{'═' * 70}{Colors.RESET}\n")


def print_file_info(filepath: str, size_mb: float):
    """Affiche les infos d'un fichier généré"""
    print(f"  {Colors.SUCCESS}✓{Colors.RESET} {filepath} ({size_mb:.2f} MB)")


def confirm_action(message: str) -> bool:
    
    response = input(f"{Colors.WARNING}{message} [o/N]: {Colors.RESET}").lower()
    return response in ['o', 'oui', 'y', 'yes']
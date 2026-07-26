import os
import csv
import json
import sys
from typing import List, Dict, Any
import requests
from bs4 import BeautifulSoup
from colorama import init, Fore, Style

# Inicializamos colorama para tener una terminal con colores estéticos
init(autoreset=True)

BASE_URL = "http://books.toscrape.com/catalogue/category/books/mystery_3/index.html"

# Tipado estricto para estructurar los datos de los libros
BookData = Dict[str, Any]

def get_page_soup(url: str) -> BeautifulSoup:
    """Realiza la petición HTTP de forma segura y retorna el objeto BeautifulSoup."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        
        # Validación de respuesta usando comparación estricta
        if response.status_code == 200:
            return BeautifulSoup(response.content, "html.parser")
        else:
            print(f"{Fore.RED}[-] Error del servidor: Código de estado {response.status_code}")
            sys.exit(1)
            
    except requests.RequestException as e:
        print(f"{Fore.RED}[-] Error de conexión de red: {e}")
        sys.exit(1)

def parse_books(soup: BeautifulSoup) -> List[BookData]:
    """Extrae la información relevante de la página parseada."""
    books_list: List[BookData] = []
    articles = soup.find_all("article", class_="product_pod")

    print(f"{Fore.CYAN}[*] Extrayendo datos de {len(articles)} productos...")

    for article in articles:
        # Extracción de título
        title_tag = article.h3.a if article.h3 else None
        title = title_tag["title"] if title_tag else "Sin título"

        # Extracción de precio
        price_tag = article.find("p", class_="price_color")
        price = price_tag.text if price_tag else "$0.00"

        # Extracción de disponibilidad
        stock_tag = article.find("p", class_="instock availability")
        # Limpieza de texto y uso estricto de == para comparar strings
        stock_status = "In Stock" if "In stock" in stock_tag.text else "Out of Stock"

        books_list.append({
            "title": title,
            "price": price,
            "availability": stock_status
        })

    return books_list

def save_to_csv(data: List[BookData], filename: str) -> None:
    """Exporta los datos extraídos a un archivo CSV ordenado."""
    keys = data[0].keys() if len(data) > 0 else []
    if len(keys) == 0:
        print(f"{Fore.YELLOW}[!] No hay datos para exportar.")
        return

    try:
        with open(filename, "w", newline="", encoding="utf-8") as output_file:
            writer = csv.DictWriter(output_file, fieldnames=keys)
            writer.writeheader()
            writer.writerows(data)
        print(f"{Fore.GREEN}[+] Datos exportados exitosamente a: {filename}")
    except IOError as e:
        print(f"{Fore.RED}[-] Error de escritura en disco (CSV): {e}")

def save_to_json(data: List[BookData], filename: str) -> None:
    """Exporta los datos extraídos a un archivo JSON formateado."""
    try:
        with open(filename, "w", encoding="utf-8") as output_file:
            json.dump(data, output_file, indent=4, ensure_ascii=False)
        print(f"{Fore.GREEN}[+] Datos exportados exitosamente a: {filename}")
    except IOError as e:
        print(f"{Fore.RED}[-] Error de escritura en disco (JSON): {e}")

def main() -> None:
    """Lógica interactiva de la CLI."""
    os.system("clear" if os.name == "posix" else "cls")
    print(f"{Fore.MAGENTA}{Style.BRIGHT}==========================================")
    print(f"{Fore.CYAN}{Style.BRIGHT}        CORE SCRAPER - MYSTERY BOOKS      ")
    print(f"{Fore.MAGENTA}{Style.BRIGHT}==========================================")
    
    print(f"{Fore.YELLOW}[*] Conectando con el servidor objetivo...")
    soup = get_page_soup(BASE_URL)
    books = parse_books(soup)

    # Menú de opciones interactivo
    while True:
        print(f"\n{Fore.WHITE}Seleccione el formato de exportación:")
        print(f"{Fore.CYAN}1. Exportar a CSV")
        print(f"{Fore.CYAN}2. Exportar a JSON")
        print(f"{Fore.CYAN}3. Salir")
        
        choice = input(f"{Fore.YELLOW}Opción [1-3]: ").strip()

        # Evaluaciones lógicas utilizando comparaciones estrictas
        if choice == "1":
            save_to_csv(books, "mystery_books.csv")
            break
        elif choice == "2":
            save_to_json(books, "mystery_books.json")
            break
        elif choice == "3":
            print(f"{Fore.GREEN}[*] Proceso finalizado. ¡Gracias por usar Core Scraper!")
            break
        else:
            print(f"{Fore.RED}[!] Opción inválida. Intente de nuevo.")

if __name__ == "__main__":
    main()
"""Voice- or text-controlled shopping list assistant."""

import argparse
import os
import re
import time
import urllib.parse
import webbrowser
from pathlib import Path

import openpyxl
import speech_recognition as sr
from langchain_ollama import OllamaLLM


OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
SHOPPING_LIST_FILE = Path(os.getenv("SHOPPING_LIST_FILE", "shopping_list.xlsx")).expanduser()


def load_or_create_list() -> list[str]:
    """Load products from the configured workbook, creating it when absent."""
    try:
        workbook = openpyxl.load_workbook(SHOPPING_LIST_FILE)
        sheet = workbook.active
        return [str(cell.value) for cell in sheet["A"][1:] if cell.value]
    except FileNotFoundError:
        save_list([])
        return []
    except (OSError, ValueError, openpyxl.utils.exceptions.InvalidFileException) as error:
        raise RuntimeError(
            f"Could not read the shopping list at '{SHOPPING_LIST_FILE}': {error}"
        ) from error


def save_list(products: list[str]) -> None:
    """Persist the current products to an Excel workbook."""
    try:
        SHOPPING_LIST_FILE.parent.mkdir(parents=True, exist_ok=True)
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "Shopping List"
        sheet["A1"] = "Products"
        for row, product in enumerate(products, start=2):
            sheet.cell(row=row, column=1, value=product)
        workbook.save(SHOPPING_LIST_FILE)
    except OSError as error:
        raise RuntimeError(
            f"Could not save the shopping list at '{SHOPPING_LIST_FILE}': {error}"
        ) from error


def add_product(product: str | None, products: list[str]) -> None:
    if not product:
        print("[ASSISTANT]: I could not identify which product to add.")
        return

    if product.casefold() in (item.casefold() for item in products):
        print(f"[ASSISTANT]: '{product.capitalize()}' is already on the list.")
        return

    normalized_product = product.capitalize()
    products.append(normalized_product)
    save_list(products)
    print(f"[ASSISTANT]: Added '{normalized_product}'.")


def remove_product(product: str | None, products: list[str]) -> None:
    if not product:
        print("[ASSISTANT]: I could not identify which product to remove.")
        return

    matching_product = next(
        (item for item in products if item.casefold() == product.casefold()), None
    )
    if not matching_product:
        print(f"[ASSISTANT]: '{product.capitalize()}' was not found on the list.")
        return

    products.remove(matching_product)
    save_list(products)
    print(f"[ASSISTANT]: Removed '{matching_product}'.")


def show_products(products: list[str]) -> None:
    if not products:
        print("[ASSISTANT]: The shopping list is empty.")
        return

    print("[ASSISTANT]: Current shopping list:")
    for product in products:
        print(f"- {product}")


def share_on_whatsapp(products: list[str]) -> None:
    if not products:
        print("[ASSISTANT]: The list is empty; there is nothing to share.")
        return

    message = "Shopping list:\n\n" + "\n".join(f"- {product}" for product in products)
    url = f"https://wa.me/?text={urllib.parse.quote(message)}"
    print("[ASSISTANT]: Opening the WhatsApp sharing link...")
    if not webbrowser.open(url):
        print(f"[ASSISTANT]: Could not open a browser. Use this link instead:\n{url}")


def listen_for_command() -> str | None:
    """Capture a Portuguese voice command using Google's recognition service."""
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            print("\n[ASSISTANT]: Say a command...")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
        text = recognizer.recognize_google(audio, language="pt-BR")
        print(f"[YOU SAID]: {text}")
        return text.casefold()
    except sr.UnknownValueError:
        print("[ASSISTANT]: I could not understand the audio.")
    except sr.WaitTimeoutError:
        print("[ASSISTANT]: No speech was detected before the timeout.")
    except sr.RequestError as error:
        print(f"[ASSISTANT]: The speech recognition service failed: {error}")
    except (AttributeError, OSError) as error:
        print(f"[ASSISTANT]: The microphone is unavailable: {error}")
    return None


def read_text_command() -> str | None:
    try:
        return input("\n[COMMAND]: ").strip().casefold()
    except (EOFError, KeyboardInterrupt):
        print("\n[ASSISTANT]: Exiting.")
        return None


def extract_product_with_llm(command: str) -> str | None:
    """Use the local LLM only to extract a product name from a command."""
    print(f"[ASSISTANT]: Extracting the product with {OLLAMA_MODEL}...")
    prompt = f"""
Extract the shopping item from the user's Portuguese sentence.
Answer only with the item name. If there is no item, answer "nada".

Example:
Sentence: "eu quero adicionar maçã verde"
Item: maçã verde

Sentence: "{command}"
Item:
"""
    try:
        started_at = time.monotonic()
        response = OllamaLLM(model=OLLAMA_MODEL).invoke(prompt).strip()
        print(f"[INFO]: Extraction took {time.monotonic() - started_at:.2f} seconds.")
        clean_response = re.sub(r"[^\w\s-]", "", response, flags=re.UNICODE).strip()
        if not clean_response or clean_response.casefold() == "nada":
            return None
        return clean_response
    except Exception as error:
        print(
            "[ASSISTANT]: Could not contact Ollama. Confirm that Ollama is running "
            f"and that the '{OLLAMA_MODEL}' model is installed. Details: {error}"
        )
        return None


def process_command(command: str, products: list[str]) -> bool:
    """Process one command and return False when the program should stop."""
    if any(word in command for word in ("listar", "lista", "mostre")):
        show_products(products)
    elif any(word in command for word in ("remover", "tira", "delete")):
        remove_product(extract_product_with_llm(command), products)
    elif any(word in command for word in ("adicionar", "incluir", "põe", "compra")):
        add_product(extract_product_with_llm(command), products)
    elif "enviar" in command:
        share_on_whatsapp(products)
    elif "sair" in command:
        print("[ASSISTANT]: See you next time!")
        return False
    else:
        print(
            "[ASSISTANT]: Command not understood. Try 'adicionar', 'remover', "
            "'listar', 'enviar', or 'sair'."
        )
    return True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--text",
        action="store_true",
        help="use typed commands instead of a microphone",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        products = load_or_create_list()
    except RuntimeError as error:
        print(f"[ERROR]: {error}")
        return 1

    print("--- AI Shopping List Agent ---")
    print(f"List file: {SHOPPING_LIST_FILE.resolve()}")
    if args.text:
        print("Text input mode. Type 'sair' to exit.")

    while True:
        command = read_text_command() if args.text else listen_for_command()
        if command is None:
            if args.text:
                break
            print("[ASSISTANT]: Switching to text input for this command.")
            command = read_text_command()
            if command is None:
                break
        if command and not process_command(command, products):
            break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

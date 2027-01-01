import os
from playwright.sync_api import sync_playwright

BASE_URL = os.getenv("FRONTEND_URL", "http://localhost:8080")


def test_frontend_end_to_end():
    console_errors = []
    page_errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.on(
            "console",
            lambda msg: console_errors.append(msg.text)
            if msg.type == "error"
            else None,
        )
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        # 1. Chargement initial
        response = page.goto(BASE_URL, wait_until="networkidle")
        assert response is not None and response.status == 200
        assert page.title() == "TP - Gestion des produits"
        assert page.locator("h1").inner_text() == "Gestion des produits"

        items = page.locator("#liste li")
        assert items.count() == 0

        # 2. Champ vide : ne doit rien envoyer ni ajouter
        page.locator("#nom").fill("   ")
        page.get_by_role("button", name="Ajouter").click()
        page.wait_for_timeout(300)
        assert items.count() == 0

        # 3. Ajout de produits valides
        page.locator("#nom").fill("Clavier")
        page.get_by_role("button", name="Ajouter").click()
        items.first.wait_for(state="visible")
        assert page.locator("#nom").input_value() == ""
        assert items.nth(0).inner_text() == "1 - Clavier"

        page.locator("#nom").fill("Souris")
        page.get_by_role("button", name="Ajouter").click()
        items.nth(1).wait_for(state="visible")
        assert items.nth(1).inner_text() == "2 - Souris"

        # 4. Persistance après rechargement
        page.reload(wait_until="networkidle")
        assert items.count() == 2
        assert items.nth(0).inner_text() == "1 - Clavier"
        assert items.nth(1).inner_text() == "2 - Souris"

        # Aucune erreur console attendue avant le test d'erreur 400 volontaire
        assert console_errors == [], f"Erreurs console inattendues: {console_errors}"

        # 5. Validation > 100 caractères -> alert() (provoque un HTTP 400 attendu)
        dialogs = []
        page.on("dialog", lambda d: (dialogs.append(d.message), d.accept()))
        page.locator("#nom").fill("a" * 101)
        page.get_by_role("button", name="Ajouter").click()
        page.wait_for_timeout(500)
        assert "Impossible d'ajouter le produit" in dialogs
        console_errors.clear()

        # 6. Sécurité XSS : textContent doit échapper le HTML/script
        xss_payload = "<img src=x onerror=\"window.__xss=true\">"
        page.locator("#nom").fill(xss_payload)
        page.get_by_role("button", name="Ajouter").click()
        items.nth(2).wait_for(state="visible")
        assert items.nth(2).inner_text() == f"3 - {xss_payload}"
        assert page.evaluate("window.__xss === undefined")

        assert console_errors == [], f"Erreurs console: {console_errors}"
        assert page_errors == [], f"Erreurs JS: {page_errors}"

        browser.close()

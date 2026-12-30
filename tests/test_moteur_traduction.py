import unittest
from unittest.mock import patch

from backend.services.moteur_traduction import (
    traduire,
    decouper_texte,
    ErreurTraduction,
    LONGUEUR_MAX_REQUETE
)


class TestMoteurTraduction(unittest.TestCase):

    def test_texte_vide(self):
        with self.assertRaises(ErreurTraduction):
            traduire("", "fr", "en")

    def test_texte_non_valide(self):
        with self.assertRaises(ErreurTraduction):
            traduire(None, "fr", "en")

    def test_langue_source_invalide(self):
        with self.assertRaises(ErreurTraduction):
            traduire("Bonjour", "xxx", "en")

    def test_langue_cible_invalide(self):
        with self.assertRaises(ErreurTraduction):
            traduire("Bonjour", "fr", "xxx")

    def test_langues_identiques(self):
        with self.assertRaises(ErreurTraduction):
            traduire("Bonjour", "fr", "fr")

    def test_limite_maximale(self):
        texte = "A" * 5001

        with self.assertRaises(ErreurTraduction):
            traduire(texte, "fr", "en")

    def test_decoupage_texte(self):
        texte = "Bienvenue chez Gi.Code Formation. " * 50

        segments = decouper_texte(texte)

        self.assertGreater(len(segments), 1)

        self.assertTrue(
            all(len(segment) <= LONGUEUR_MAX_REQUETE
                for segment in segments)
        )

        self.assertEqual("".join(segments), texte)

    def test_decoupage_texte_sans_espaces(self):
        texte = "A" * 1300

        segments = decouper_texte(texte)

        self.assertTrue(
            all(len(segment) <= LONGUEUR_MAX_REQUETE
                for segment in segments)
        )

        self.assertEqual("".join(segments), texte)

    @patch("backend.services.moteur_traduction.traduire_segment")
    def test_traduction_plusieurs_segments(self, mock_traduire):
        mock_traduire.return_value = "TRADUIT"

        texte = "Bienvenue chez Gi.Code Formation. " * 30

        resultat = traduire(texte, "fr", "en")

        self.assertGreater(mock_traduire.call_count, 1)

        self.assertEqual(
            resultat["langue_source"], "fr"
        )

        self.assertEqual(
            resultat["langue_cible"], "en"
        )

        self.assertEqual(
            resultat["fournisseur"], "MyMemory"
        )

        self.assertTrue(
            resultat["traduction"]
        )

    @patch("backend.services.moteur_traduction.traduire_segment")
    def test_propagation_erreur_segment(self, mock_traduire):
        mock_traduire.side_effect = ErreurTraduction(
            "Erreur simulée."
        )

        with self.assertRaises(ErreurTraduction):
            traduire("Bonjour", "fr", "en")


if __name__ == "__main__":
    unittest.main(verbosity=2)

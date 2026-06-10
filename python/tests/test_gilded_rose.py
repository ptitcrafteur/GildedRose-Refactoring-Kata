# -*- coding: utf-8 -*-
import unittest
import random

from gilded_rose import Item, GildedRose


class GildedRoseTest(unittest.TestCase):
    """Classe contenant plusieurs tests unitaires pour vérifier le comportement de la classe GildedRose."""

    def update_single_item(self, item):
        """Methode de base pour creer une instance de GildedRose avec un seul item, mettre à jour sa qualité selon un nombre de jours,
          et retourner l'item mis à jour."""
        gilded_rose = GildedRose([item])
        gilded_rose.update_quality()
        return item

    def test_random_items_update_expected_values(self):
        """Vérifie le résultat exact de mise à jour sur trois articles aléatoires."""
        rng = random.Random(42)
        item_templates = [
            ("foo", lambda: rng.randint(0, 20), lambda: rng.randint(0, 50)),
            ("Aged Brie", lambda: rng.randint(0, 20), lambda: rng.randint(0, 50)),
            ("Backstage passes to a TAFKAL80ETC concert", lambda: rng.randint(0, 20), lambda: rng.randint(0, 50)),
            ("Conjured Mana Cake", lambda: rng.randint(0, 20), lambda: rng.randint(0, 50)),
            ("Sulfuras, Hand of Ragnaros", lambda: 0, lambda: 80),
        ]

        items = []
        expected = []

        def expected_after_one_day(name: str, sell_in: int, quality: int) -> tuple[int, int]:
            if name == "Sulfuras, Hand of Ragnaros":
                return sell_in, quality

            next_sell_in = sell_in - 1

            if name == "Aged Brie":
                next_quality = min(50, quality + 1)
                if next_sell_in < 0:
                    next_quality = min(50, next_quality + 1)
                return next_sell_in, next_quality

            if name == "Backstage passes to a TAFKAL80ETC concert":
                if next_sell_in < 0:
                    return next_sell_in, 0

                next_quality = min(50, quality + 1)
                if sell_in < 11:
                    next_quality = min(50, next_quality + 1)
                if sell_in < 6:
                    next_quality = min(50, next_quality + 1)
                return next_sell_in, next_quality

            degradation = 2 if name.startswith("Conjured") else 1
            next_quality = max(0, quality - degradation)
            if next_sell_in < 0:
                next_quality = max(0, next_quality - degradation)
            return next_sell_in, next_quality

        # On génère trois articles aléatoires à partir des templates.
        for _ in range(3):
            name, sell_in_factory, quality_factory = rng.choice(item_templates)
            sell_in = sell_in_factory()
            quality = quality_factory()
            items.append(Item(name, sell_in, quality))
            expected.append((name, *expected_after_one_day(name, sell_in, quality)))

        GildedRose(items).update_quality()

        # On vérifie le résultat exact pour chaque article après la mise à jour.
        for item, (name, expected_sell_in, expected_quality) in zip(items, expected):
            self.assertEqual(name, item.name)
            self.assertEqual(expected_sell_in, item.sell_in)
            self.assertEqual(expected_quality, item.quality)

    def test_normal_items_degrade_by_1(self):
        """Les articles normaux perdent un point de qualité par jour avant la date limite de vente."""
        item = self.update_single_item(Item("foo", 10, 20))
        self.assertEqual(9, item.sell_in)
        self.assertEqual(19, item.quality)

    def test_sell_by_date_passed_degrades_twice_as_fast(self):
        """Les articles normaux perdent deux points de qualité par jour une fois la date limite de vente est dépassée."""
        item = self.update_single_item(Item("foo", 0, 20))
        self.assertEqual(-1, item.sell_in)
        self.assertEqual(18, item.quality)

    def test_quality_never_below_zero(self):
        """La qualité ne peut jamais être inférieure à zéro pour les articles."""
        item = self.update_single_item(Item("foo", 0, 0))
        self.assertEqual(-1, item.sell_in)
        self.assertEqual(0, item.quality)

    def test_aged_brie_increases_in_quality(self):
        """Aged Brie prend de la valeur avec le temps."""
        item = self.update_single_item(Item("Aged Brie", 10, 20))
        self.assertEqual(9, item.sell_in)
        self.assertEqual(21, item.quality)

    def test_quality_never_above_50(self):
        """Aucun article non légendaire ne peut dépasser 50 en qualité."""
        item = self.update_single_item(Item("Aged Brie", 10, 50))
        self.assertEqual(9, item.sell_in)
        self.assertEqual(50, item.quality)

    def test_sulfuras_never_changes(self):
        """Sulfuras conserve à la fois sa date limite de vente et sa qualité légendaire à 80."""
        item = self.update_single_item(Item("Sulfuras, Hand of Ragnaros", 0, 80))
        self.assertEqual(0, item.sell_in)
        self.assertEqual(80, item.quality)

    def test_backstage_passes_increase_faster_near_the_concert(self):
        """Les tickets de concert gagnent en qualité plus rapidement lorsque dix jours ou moins restent avant le concert."""
        item = self.update_single_item(Item("Backstage passes to a TAFKAL80ETC concert", 10, 20))
        self.assertEqual(9, item.sell_in)
        self.assertEqual(22, item.quality)

    def test_backstage_passes_drop_to_zero_after_the_concert(self):
        """Les tickets de concert deviennent sans valeur après la date du concert."""
        item = self.update_single_item(Item("Backstage passes to a TAFKAL80ETC concert", 0, 20))
        self.assertEqual(-1, item.sell_in)
        self.assertEqual(0, item.quality)

    def test_conjured_items_degrade_twice_as_fast_as_normal_items(self):
        """Les articles conjurés perdent de la qualité deux fois plus vite que les articles normaux."""
        item = self.update_single_item(Item("Conjured Mana Cake", 10, 20))
        self.assertEqual(9, item.sell_in)
        self.assertEqual(18, item.quality)

        
if __name__ == '__main__':
    unittest.main()

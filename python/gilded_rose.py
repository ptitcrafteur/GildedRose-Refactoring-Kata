# -*- coding: utf-8 -*-
from __future__ import annotations

AGED_BRIE = "Aged Brie"
BACKSTAGE_PASSES = "Backstage passes to a TAFKAL80ETC concert"
SULFURAS = "Sulfuras, Hand of Ragnaros"
CONJURED_PREFIX = "Conjured"

class GildedRose(object):
    """Moteur de mise à jour quotidienne de l'inventaire.

    Cette classe applique les règles de variation de qualité et de sell_in
    pour tous les articles du kata Gilded Rose.
    """

    def __init__(self, items: list[Item]) -> None:
        """Constructeur de la classe GildedRose. Initialise l'inventaire."""
        self.items = items

    def _increase_quality(self, item: Item) -> None:
        """Augmente la qualité d'un article de 1 sans dépasser 50."""
        if item.quality < 50:
            item.quality = item.quality + 1

    def _decrease_quality(self, item: Item) -> None:
        """Diminue la qualité d'un article de 1 sans passer sous 0."""
        if item.quality > 0:
            item.quality = item.quality - 1

    def _update_before_expiration(self, item: Item, is_conjured: bool) -> None:
        """Applique les règles de qualité avant la date limite de vente."""
        if item.name == AGED_BRIE or item.name == BACKSTAGE_PASSES:
            self._increase_quality(item)
            if item.name == BACKSTAGE_PASSES:
                if item.sell_in < 11:
                    self._increase_quality(item)
                if item.sell_in < 6:
                    self._increase_quality(item)
            return

        self._decrease_quality(item)
        if is_conjured:
            # Les articles conjurés perdent un point de qualité supplémentaire chaque jour.
            self._decrease_quality(item)

    def _update_after_expiration(self, item: Item, is_conjured: bool) -> None:
        """Applique les règles de qualité après la date limite de vente."""
        if item.name == AGED_BRIE:
            self._increase_quality(item)
            return

        if item.name == BACKSTAGE_PASSES:
            item.quality = 0 # Permet de s'assurer que la qualité tombe à zéro après le concert
            return

        self._decrease_quality(item)
        if is_conjured:
            # Après la date limite de vente, les articles conjurés continuent de se dégrader deux fois plus vite.
            self._decrease_quality(item)

    def update_quality(self) -> None:
        """Met à jour un jour d'inventaire pour tous les articles.

        La méthode modifie les attributs sell_in et quality en place selon
        les règles métier propres à chaque type d'article.
        """
        for item in self.items:
            if item.name == SULFURAS:
                continue # Sulfuras ne change jamais de qualité ni de sell_in

            is_conjured = item.name.startswith(CONJURED_PREFIX)
            self._update_before_expiration(item, is_conjured)

            item.sell_in = item.sell_in - 1
            if item.sell_in < 0:
                self._update_after_expiration(item, is_conjured)


class Item:
    """Classe représentant un article avec un nom, une date limite de vente et une qualité."""

    def __init__(self, name: str, sell_in: int, quality: int) -> None:
        """Crée un article d'inventaire."""
        self.name = name
        self.sell_in = sell_in
        self.quality = quality

    def __repr__(self) -> str:
        """Retourne la représentation texte attendue par les tests du kata."""
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)

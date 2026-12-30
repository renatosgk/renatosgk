"""Gera o galho de cerejeira a partir das contribuições do GitHub.

Cada dia com contribuição vira um cacho de flores: quanto mais contribuições, mais cheio e vermelho.
Uso: GITHUB_TOKEN=... python scripts/sakura.py <usuario> <pasta_de_saida>
"""
import json
import math
import os
import random
import sys
import urllib.request

# "0".."9" e "月" já convertidos em curvas: (path, largura)
GLYPHS = {
    "0": ("M8.4 -6.8Q8.5 -6 8.4 -5Q8.4 -4.1 8.3 -3.3Q8.2 -2.5 8 -1.9Q7.9 -1.8 7.9 -1.6Q7.8 -1.5 7.7 -1.4Q7.4 -1 7 -0.6Q6.6 -0.2 6.2 -0Q5.7 0.2 5 0.2Q4.2 0.2 3.6 -0.2Q3 -0.5 2.6 -1.2Q2.2 -1.8 1.9 -2.6Q1.7 -3.4 1.6 -4.2Q1.5 -4.8 1.6 -5.5Q1.6 -6.2 1.7 -6.8Q1.9 -7.6 2.2 -8.3Q2.4 -9 2.9 -9.4Q3.5 -9.9 4.3 -10.1Q5 -10.2 5.7 -10.1Q6.5 -9.9 7 -9.4Q7.6 -9 7.9 -8.3Q8.1 -8 8.2 -7.6Q8.3 -7.2 8.4 -6.8ZM7.2 -3.9Q7.2 -4.6 7.2 -5.3Q7.2 -6.1 7.1 -6.8Q7 -7.5 6.9 -8.1Q6.7 -8.7 6.5 -9.1Q6.2 -9.4 5.7 -9.6Q5.2 -9.7 4.7 -9.6Q4.3 -9.5 4 -9.3Q3.6 -9 3.3 -8.3Q3.1 -7.7 3 -6.8Q2.9 -5.9 3 -4.9Q3 -3.9 3.1 -3Q3.3 -2.1 3.4 -1.6Q3.8 -1 4.4 -0.7Q5 -0.4 5.8 -0.7Q6.5 -1.2 6.8 -1.9Q7.1 -2.7 7.2 -3.9Z", 10.1),
    "1": ("M7 -0.3Q6.8 -0.1 6.3 -0.1Q5.9 -0.1 5.4 -0.1Q5.3 -0.1 5.2 -0.1Q5 -0.2 4.9 -0.2Q4.6 -0 4.1 -0Q3.6 -0 3.4 -0.3Q3.5 -0.7 3.9 -0.9Q4.2 -1 4.7 -1.1Q4.8 -2.5 4.8 -3.9Q4.8 -5.3 4.7 -6.8Q4.7 -7.3 4.7 -7.8Q4.7 -8.2 4.7 -8.7Q4.4 -8.7 4 -8.8Q3.7 -8.9 3.5 -9Q3.3 -9.2 3.4 -9.4Q3.4 -9.5 3.7 -9.6Q3.9 -9.7 4.3 -9.8Q4.7 -9.8 5.1 -9.8Q5.5 -9.8 5.8 -9.8Q6.1 -9.8 6.3 -9.7Q6 -9.2 6 -8.4Q5.9 -7.7 5.9 -6.8Q5.9 -6.3 5.9 -5.8Q5.9 -5.3 5.9 -4.7Q5.9 -4.4 5.9 -4.2Q5.9 -3.9 5.9 -3.6Q5.9 -2.8 5.9 -2.1Q5.9 -1.4 6 -1Q6.2 -0.9 6.4 -0.8Q6.6 -0.8 6.8 -0.7Q7 -0.6 7 -0.3Z", 10.1),
    "2": ("M8.1 -2.6Q8.4 -2.2 8.3 -1.8Q8.3 -1.3 8.1 -0.9Q8.1 -0.7 8 -0.5Q8 -0.3 8 -0.2Q7.2 -0.1 6.2 -0.1Q5.3 -0 4.3 -0.1Q3.6 -0.1 3 -0.1Q2.4 -0.1 1.8 -0Q1.8 -0.2 1.8 -0.3Q1.8 -0.4 1.8 -0.6Q1.8 -0.7 1.8 -0.9Q1.9 -1 1.9 -1.1Q2.1 -1.3 2.2 -1.6Q2.2 -1.9 2.4 -2.2Q2.9 -3.1 3.5 -3.7Q4.2 -4.3 5 -4.8Q5.8 -5.4 6.4 -6Q6.6 -6.2 6.6 -6.4Q6.7 -6.6 6.8 -6.8Q6.8 -7.2 6.8 -7.6Q6.8 -8 6.7 -8.4Q6.5 -8.9 6.1 -9.1Q5.6 -9.4 5.1 -9.4Q4.7 -9.4 4.4 -9.2Q4 -9 3.8 -8.8Q3.5 -8.5 3.4 -8.2Q3.3 -8 3.3 -7.6Q3.3 -7.2 3.3 -6.8Q3.2 -6.5 2.9 -6.4Q2.6 -6.3 2.3 -6.4Q2 -6.6 1.9 -6.8Q1.8 -7.2 2 -7.7Q2.1 -8.2 2.5 -8.7Q3 -9.3 3.7 -9.7Q4.4 -10.1 5.4 -10Q6.3 -10 7 -9.6Q7.6 -9.1 7.9 -8.4Q8.2 -7.6 8.1 -6.8Q7.9 -6.1 7.5 -5.4Q7.3 -5.3 7.1 -5.1Q6.9 -4.9 6.8 -4.8Q6.2 -4.3 5.6 -4Q5 -3.6 4.4 -3.3Q3.9 -2.9 3.4 -2.4Q3 -1.9 2.8 -1.2Q3.9 -1.1 4.9 -1.2Q5.9 -1.2 7 -1.3Q7.2 -1.4 7.3 -1.6Q7.3 -1.8 7.4 -2Q7.5 -2.2 7.7 -2.4Q7.8 -2.6 8.1 -2.6Z", 10.1),
    "3": ("M8.1 -1.8Q7.9 -1.4 7.7 -1.1Q7.5 -0.9 7.2 -0.7Q6.9 -0.4 6.6 -0.2Q5.9 0.1 5 0.2Q4.1 0.2 3.3 -0.1Q2.6 -0.4 2.2 -0.9Q1.8 -1.4 1.8 -2.3Q2 -2.6 2.4 -2.6Q2.8 -2.7 3 -2.5Q3.1 -2.3 3.1 -2.1Q3.1 -1.9 3.1 -1.8Q3.1 -1.6 3.1 -1.5Q3.1 -1.4 3.2 -1.2Q3.3 -0.9 3.7 -0.7Q4.1 -0.5 4.6 -0.5Q5.1 -0.5 5.5 -0.6Q5.8 -0.7 6.1 -0.9Q6.4 -1.2 6.7 -1.5Q6.9 -1.8 7 -2.2Q7 -2.6 6.9 -3Q6.9 -3.5 6.7 -3.9Q6.5 -4.4 6.1 -4.6Q5.8 -4.8 5.5 -4.8Q5.2 -4.8 4.9 -4.8Q4.6 -4.7 4.4 -4.7Q4.1 -4.7 3.8 -4.8Q3.8 -5 3.8 -5.1Q3.8 -5.3 3.9 -5.4Q3.9 -5.4 3.9 -5.5Q4 -5.5 4 -5.6Q4.7 -5.6 5.4 -5.9Q6 -6.1 6.4 -6.6Q6.5 -6.7 6.6 -6.8Q6.9 -7.4 6.7 -8.2Q6.6 -8.8 6.1 -9.1Q5.7 -9.4 5.1 -9.4Q4.6 -9.4 4.1 -9.1Q3.6 -8.9 3.4 -8.4Q3.4 -8 3.3 -7.7Q3.2 -7.4 3 -7.2Q2.7 -7.2 2.6 -7.2Q2.4 -7.3 2.3 -7.4Q2.2 -7.4 2.2 -7.4Q2.2 -7.5 2.1 -7.5Q2 -8.1 2.2 -8.5Q2.4 -9 2.9 -9.3Q3.3 -9.7 3.9 -9.9Q4.7 -10.1 5.5 -10.1Q6.4 -10 6.9 -9.7Q7.1 -9.6 7.4 -9.3Q7.6 -9 7.8 -8.6Q7.9 -8.3 7.9 -8Q8 -7.4 7.8 -6.8Q7.6 -6.3 7.2 -6Q6.9 -5.6 6.3 -5.5Q6.8 -5.2 7.2 -4.7Q7.7 -4.3 7.9 -3.8Q8.1 -3.3 8.2 -2.8Q8.3 -2.3 8.1 -1.8Z", 10.1),
    "4": ("M8.4 -3Q8.4 -2.8 8.1 -2.7Q7.7 -2.5 7 -2.6Q7 -2.5 7 -2.4Q7 -2.4 7 -2.3Q6.9 -2 6.9 -1.8Q6.9 -1.6 6.9 -1.4Q7 -1.1 7.2 -1Q7.3 -0.9 7.5 -0.8Q7.7 -0.7 7.9 -0.6Q8 -0.5 7.9 -0.2Q7.5 -0.1 6.9 -0Q6.3 0 5.8 -0Q5.2 -0 4.8 -0Q4.8 -0.1 4.7 -0.1Q4.7 -0.2 4.7 -0.3Q4.7 -0.4 4.7 -0.5Q4.9 -0.6 5.1 -0.7Q5.2 -0.7 5.4 -0.8Q5.6 -0.8 5.8 -0.9Q5.8 -1.1 5.8 -1.4Q5.8 -1.7 5.8 -2Q5.8 -2.2 5.8 -2.3Q5.8 -2.5 5.8 -2.6Q5.1 -2.7 4.3 -2.6Q3.5 -2.6 2.7 -2.6Q2.3 -2.6 2 -2.6Q1.6 -2.6 1.3 -2.6Q1.3 -2.8 1.2 -3Q1.1 -3.2 1 -3.4Q1.7 -4.2 2.4 -5Q3.1 -5.9 3.8 -6.8Q4.3 -7.6 4.9 -8.3Q5.4 -9.1 5.9 -9.8Q6.1 -10 6.4 -10.1Q6.7 -10.3 7 -10.2Q7.3 -10.1 7.4 -9.8Q7.4 -9.6 7.4 -9.6Q7.3 -9.5 7.2 -9.4Q7.2 -9.4 7.1 -9.3Q7.1 -9.3 7.1 -9.1Q7 -8.5 7 -8Q7 -7.4 7 -6.8Q7 -6 7 -5.2Q7 -4.4 7 -3.5Q7.6 -3.7 8 -3.5Q8.4 -3.3 8.4 -3ZM5.8 -6.9Q5.8 -7.1 5.8 -7.4Q5.8 -7.7 5.8 -7.9Q5.8 -8.1 5.8 -8.1Q5.6 -7.8 5.4 -7.5Q5.2 -7.1 4.9 -6.8Q4.3 -6 3.7 -5.2Q3 -4.4 2.5 -3.5Q2.9 -3.6 3.4 -3.6Q3.8 -3.6 4.3 -3.5Q4.6 -3.5 5 -3.5Q5.4 -3.5 5.8 -3.5Q5.9 -4 5.9 -4.6Q5.9 -5.1 5.8 -5.8Q5.8 -6 5.8 -6.3Q5.8 -6.6 5.8 -6.8Z", 10.1),
    "5": ("M8.4 -2.4Q8.3 -2.2 8.2 -2.1Q8.1 -1.9 8 -1.8Q7.9 -1.6 7.9 -1.3Q7.8 -1.2 7.6 -1Q7.5 -0.8 7.3 -0.6Q6.6 -0.1 5.6 0.1Q4.5 0.3 3.5 -0Q3.1 -0.1 2.7 -0.4Q2.4 -0.7 2.1 -1Q1.9 -1.4 2 -1.8Q2.1 -2.1 2.4 -2.2Q2.7 -2.4 3.1 -2.3Q3.3 -2.1 3.3 -1.8Q3.4 -1.4 3.4 -1.1Q3.5 -0.8 3.7 -0.6Q4.6 -0.3 5.4 -0.4Q6.2 -0.5 6.8 -1.2Q7 -1.5 7.1 -1.9Q7.2 -2.3 7.2 -2.7Q7.2 -3.4 6.9 -4.1Q6.6 -4.7 6.2 -5.2Q5.7 -5.6 5.1 -5.6Q4.7 -5.6 4.4 -5.5Q4.1 -5.4 3.7 -5.2Q3.5 -5 3.3 -4.7Q3.1 -4.4 3 -4.2Q2.9 -3.9 2.7 -3.7Q2.4 -3.8 2.3 -4Q2.2 -4.2 2.2 -4.5Q2.2 -4.7 2.2 -5Q2.2 -5.1 2.2 -5.1Q2.3 -5.5 2.3 -5.9Q2.4 -6.4 2.4 -6.8Q2.5 -7.4 2.6 -8Q2.6 -8.6 2.7 -9.1Q2.7 -9.2 2.6 -9.3Q2.6 -9.3 2.6 -9.4Q2.6 -9.5 2.6 -9.6Q2.6 -9.8 2.7 -9.9Q3.1 -9.8 3.6 -9.8Q4.1 -9.8 4.6 -9.8Q5.5 -9.8 6.4 -9.8Q7.3 -9.8 8.1 -9.7Q8.2 -9.5 8.1 -9.2Q8 -9 7.9 -8.8Q7.9 -8.7 7.9 -8.7Q7.4 -8.6 6.8 -8.6Q6.2 -8.6 5.5 -8.7Q5 -8.7 4.5 -8.7Q3.9 -8.7 3.4 -8.7Q3.4 -8.2 3.3 -7.8Q3.3 -7.3 3.3 -6.8Q3.2 -6.5 3.2 -6.2Q3.2 -5.8 3.2 -5.5Q3.7 -5.8 4.2 -6Q4.8 -6.1 5.4 -6.2Q6 -6.2 6.5 -6Q7.1 -5.8 7.6 -5.2Q8 -4.6 8.3 -3.9Q8.5 -3.1 8.4 -2.4Z", 10.1),
    "6": ("M8.5 -3.2Q8.5 -2.3 8.2 -1.5Q7.8 -0.7 7.1 -0.3Q7 -0.2 6.9 -0.2Q6.9 -0.2 6.8 -0.2Q6.3 -0 5.7 0.1Q5.1 0.2 4.4 0.1Q3.9 0 3.4 -0.4Q2.9 -0.8 2.5 -1.4Q2.2 -2 2 -2.7Q1.8 -3.4 1.8 -4.1Q1.8 -4.8 1.9 -5.5Q1.9 -6.2 2.1 -6.8Q2.1 -7 2.2 -7.2Q2.2 -7.3 2.3 -7.5Q2.3 -7.6 2.5 -7.7Q2.6 -7.8 2.7 -8Q2.8 -8.2 2.9 -8.5Q2.9 -8.8 3.1 -9Q3.5 -9.5 4.1 -9.8Q4.7 -10.1 5.5 -10.1Q6.2 -10.2 6.9 -9.9Q7.6 -9.7 8.2 -9.2Q8.2 -9.2 8.2 -9.1Q8.2 -9 8.2 -9Q8.3 -8.8 8.3 -8.6Q8.4 -8.4 8.3 -8.2Q8.1 -7.9 7.8 -7.8Q7.5 -7.8 7.3 -8Q7 -8.1 6.9 -8.4Q6.8 -8.7 6.9 -9Q6.1 -9.5 5.3 -9.3Q4.6 -9.1 4 -8.5Q3.4 -7.8 3.2 -6.8Q3.2 -6.5 3.1 -6.2Q3.1 -5.8 3.2 -5.5Q3.5 -5.8 4.1 -6.1Q4.8 -6.4 5.4 -6.4Q6.1 -6.5 6.7 -6.3Q7.3 -6.1 7.7 -5.7Q8.1 -5.2 8.3 -4.5Q8.5 -3.9 8.5 -3.2ZM7.3 -3.4Q7.3 -4 7.1 -4.6Q6.9 -5.1 6.5 -5.4Q6.1 -5.7 5.5 -5.7Q5 -5.7 4.6 -5.5Q4.1 -5.2 3.8 -4.9Q3.5 -4.6 3.3 -4.3Q3.1 -3.8 3.1 -3.2Q3.1 -2.5 3.3 -2Q3.5 -1.5 3.8 -1.2Q4.2 -0.8 4.7 -0.7Q5.3 -0.6 5.8 -0.7Q6.3 -0.9 6.6 -1.2Q6.7 -1.3 6.8 -1.6Q7 -1.9 7.1 -2.2Q7.2 -2.6 7.2 -2.9Q7.3 -3.2 7.3 -3.4Z", 10.1),
    "7": ("M8.7 -9.5Q8.8 -9.4 8.7 -9.2Q8.6 -9 8.4 -8.8Q8.2 -8.6 8.1 -8.4Q8 -8.4 8 -8.3Q7.9 -8.3 7.9 -8.2Q7.5 -7.6 7.1 -6.8Q7 -6.4 6.8 -6Q6.6 -5.6 6.5 -5.2Q6.1 -4.4 5.8 -3.6Q5.4 -2.8 5.3 -2Q5.3 -1.8 5.2 -1.6Q5.2 -1.4 5.2 -1.2Q5.2 -0.8 5.1 -0.4Q5.1 -0 4.8 0.3Q4.6 0.4 4.3 0.3Q4 0.3 3.9 0.1Q3.6 -0.2 3.7 -0.7Q3.7 -1.2 3.9 -1.8Q4.1 -2.3 4.3 -2.9Q4.3 -2.9 4.3 -2.9Q4.7 -3.9 5.2 -4.9Q5.7 -5.9 6.3 -6.8Q6.6 -7.4 6.9 -7.9Q7.2 -8.4 7.4 -8.9Q6.3 -8.9 5.1 -8.8Q3.9 -8.8 3 -8.8H3Q2.8 -8.5 2.7 -8.2Q2.6 -7.8 2.5 -7.4Q2.4 -7.1 2 -6.9Q1.6 -7.1 1.7 -7.4Q1.7 -7.7 1.8 -8Q1.8 -8.1 1.9 -8.2Q1.9 -8.3 1.9 -8.4Q2 -8.8 2 -9.1Q2 -9.5 2.2 -9.8Q2.5 -9.8 2.9 -9.8Q3.3 -9.8 3.7 -9.8Q4.6 -9.8 5.7 -9.8Q6.7 -9.8 7.6 -9.8Q7.7 -9.8 7.8 -9.8Q7.8 -9.8 7.9 -9.8Q8.2 -9.8 8.4 -9.8Q8.6 -9.7 8.7 -9.5Z", 10.1),
    "8": ("M8.4 -3Q8.5 -2.3 8.2 -1.7Q7.9 -1.1 7.4 -0.7Q6.9 -0.3 6.3 -0Q5.6 0.2 4.8 0.2Q4.7 0.1 4.5 0.1Q4.4 0.1 4.3 0.1Q4.1 0 3.8 -0Q3.6 -0.1 3.3 -0Q3.2 -0.1 3 -0.2Q2.9 -0.3 2.6 -0.3Q2.2 -0.8 1.9 -1.4Q1.6 -2 1.7 -2.7Q1.7 -3.4 2.1 -4Q2.4 -4.5 3 -4.7Q3.5 -4.9 4.1 -5.1Q3.7 -5.2 3.5 -5.4Q3.3 -5.5 3.1 -5.6Q2.9 -5.8 2.5 -5.9Q2.2 -6.4 2.1 -6.8Q2 -7.5 2.2 -8.1Q2.4 -8.7 2.8 -9.1Q3.3 -9.7 4.2 -10Q5 -10.2 5.9 -10Q6.4 -9.9 6.8 -9.6Q7.3 -9.3 7.7 -8.9Q8 -8.5 8.1 -8.1Q8.1 -7.7 8.1 -7.4Q8 -7 7.9 -6.8Q7.6 -6.3 7.1 -6Q6.6 -5.7 6.1 -5.4Q6.6 -5.1 7.1 -4.8Q7.6 -4.5 7.9 -4.1Q8.3 -3.7 8.4 -3ZM7.3 -2.5Q7.3 -3 7 -3.3Q6.8 -3.7 6.3 -4Q6.3 -4 6.2 -4Q6.2 -4 6.1 -4Q6 -4 6 -4Q5.9 -4 5.9 -4Q5.7 -4.1 5.6 -4.3Q5.4 -4.5 5.3 -4.5Q5.1 -4.6 5 -4.6Q4.8 -4.6 4.7 -4.6Q4.7 -4.6 4.7 -4.6Q4.4 -4.5 4 -4.4Q3.7 -4.2 3.4 -4Q3 -3.8 2.9 -3.6Q2.8 -3.3 2.7 -2.8Q2.7 -2.4 2.8 -2Q2.9 -1.6 3.1 -1.3Q3.3 -1 3.4 -0.9Q3.7 -0.7 4.1 -0.6Q4.5 -0.5 4.9 -0.5Q5.4 -0.5 5.8 -0.6Q6.1 -0.6 6.4 -0.8Q6.8 -1 7 -1.5Q7.3 -2.1 7.3 -2.5ZM6.9 -8.3Q6.7 -8.8 6.2 -9.1Q5.7 -9.3 5.1 -9.3Q4.4 -9.3 3.9 -9.1Q3.3 -8.8 3.2 -8.3Q3 -7.8 3.2 -7.4Q3.3 -7.1 3.6 -6.8Q3.6 -6.8 3.8 -6.7Q4 -6.6 4.3 -6.4Q4.6 -6.2 4.9 -6Q5.2 -5.8 5.4 -5.6Q5.8 -5.8 6.2 -6.1Q6.6 -6.4 6.8 -6.8Q7 -7.1 7 -7.5Q7.1 -7.9 6.9 -8.3Z", 10.1),
    "9": ("M8.2 -5.5Q8.2 -4.6 8.1 -3.6Q7.9 -2.7 7.6 -1.9Q7.3 -1.1 6.8 -0.7Q6.4 -0.3 5.8 -0.1Q5.3 0 4.8 0.2Q4.3 0.1 3.8 0Q3.3 -0.1 2.9 -0.3Q2.4 -0.6 2.2 -0.9Q1.9 -1.2 2 -1.7Q2.1 -2.4 3 -2.4Q3.3 -2.2 3.4 -2Q3.4 -1.7 3.4 -1.5Q3.4 -1.2 3.5 -1Q3.5 -0.8 3.7 -0.6Q3.9 -0.4 4.2 -0.4Q4.5 -0.4 4.9 -0.4Q5.2 -0.5 5.5 -0.6Q6 -0.9 6.3 -1.4Q6.6 -2 6.7 -2.8Q6.8 -3.5 6.8 -4.2Q6.5 -3.9 5.9 -3.7Q5.4 -3.5 4.8 -3.5Q4.2 -3.5 3.6 -3.7Q3 -3.8 2.5 -4.1Q2.1 -4.6 1.9 -5.2Q1.6 -5.8 1.6 -6.5Q1.6 -6.6 1.6 -6.7Q1.6 -6.7 1.6 -6.8Q1.7 -7.6 2 -8.3Q2.3 -9.1 2.8 -9.5Q3.3 -9.8 3.9 -10Q4.5 -10.1 5.2 -10.1Q5.8 -10 6.4 -9.8Q7 -9.5 7.3 -9.2Q7.6 -8.7 7.8 -8.1Q8 -7.5 8.1 -6.8Q8.2 -6.2 8.2 -5.5ZM7 -6.1Q7 -6.4 7 -6.8Q6.9 -7.4 6.7 -8Q6.4 -8.6 6 -9Q5.5 -9.4 5 -9.4Q4.4 -9.4 3.9 -9Q3.5 -8.6 3.2 -8Q2.9 -7.5 2.8 -6.8Q2.7 -6.2 3 -5.6Q3 -5.4 3.1 -5.3Q3.2 -5.2 3.3 -5.1Q3.4 -5 3.5 -4.8Q3.6 -4.7 3.6 -4.5Q4.1 -4.2 4.7 -4.3Q5.3 -4.3 5.8 -4.5Q6.3 -4.7 6.6 -5.1Q6.9 -5.5 7 -6.1Z", 10.1),
    "月": ("M12.7 -10.3Q12.7 -10.1 12.5 -10Q12.3 -9.9 12 -9.7Q11.8 -9.6 11.6 -9.5Q11.3 -9.4 11.2 -9.3Q11 -8.7 10.9 -8Q10.9 -7.3 10.9 -6.6Q10.9 -5.3 11.1 -4.1Q11.2 -2.8 11.2 -1.6Q11.3 -0.9 11.2 -0.1Q11.1 0.8 10.6 1.3Q9.8 1.4 9.1 1.1Q8.4 0.8 7.8 0.4L7.3 0.3Q7.3 0.3 7.5 0.3Q7.5 0.3 7.5 0.3Q7.4 0.1 7.2 0.1Q7 0 6.9 -0Q6.7 -0.1 6.6 -0.3Q6.6 -0.3 6.7 -0.3Q6.7 -0.4 6.8 -0.4Q6.8 -0.4 6.8 -0.4Q6.8 -0.4 6.6 -0.5Q6.5 -0.5 6.3 -0.5Q6.6 -0.5 7 -0.5Q7.4 -0.5 7.8 -0.5Q8.3 -0.5 8.7 -0.5Q9.1 -0.5 9.3 -0.5Q9.5 -0.5 9.5 -0.7Q9.5 -0.9 9.6 -1.1Q9.6 -1.4 9.7 -1.5Q9.8 -2.2 9.7 -3.1Q9.7 -4 9.7 -4.9Q9.6 -5.1 9.6 -5.3Q9.6 -5.5 9.6 -5.7Q9.6 -6.3 9.6 -6.9Q9.6 -7.5 9.6 -8.1Q9.6 -8.7 9.6 -9.2Q9.6 -9.8 9.6 -10.4Q9.6 -10.6 9.4 -10.6Q8.4 -10.5 7.3 -10.4Q6.3 -10.4 5.1 -10.2Q5.1 -10.1 5.1 -9.8Q5.2 -9.6 5.2 -9.3Q5.3 -8.9 5.4 -8.6Q5.4 -8.2 5.4 -8Q5.7 -8 6.1 -8Q6.5 -8.1 6.9 -8.1Q7.4 -8.2 7.9 -8.3Q8.3 -8.3 8.7 -8.1Q9.1 -8 9.3 -7.5Q8.3 -7.4 7.3 -7.3Q6.4 -7.2 5.4 -7Q5.3 -6.5 5.2 -6.1Q5.2 -5.7 5.1 -5.2Q5.8 -5.1 6.6 -5.2Q7.3 -5.3 8 -5.5Q8.5 -5.3 8.9 -5.1Q9.3 -5 9.4 -4.6Q8.4 -4.4 7.3 -4.3Q6.1 -4.3 5 -4.1Q4.7 -3.1 4.5 -2.3Q4.3 -1.5 4.1 -0.7Q3.9 0 3.5 0.7Q3.4 0.7 3.3 0.7Q3.2 0.8 3.1 0.8Q3.1 0.8 3.2 0.7Q3.2 0.7 3.1 0.6Q3 0.7 3 0.6Q2.9 0.7 3 0.8Q3 0.8 3 0.9Q2.9 0.8 2.8 0.8Q2.8 0.9 2.7 0.9Q2.7 0.9 2.7 1Q2.6 0.9 2.6 0.9Q2.6 0.9 2.6 0.8Q2.5 0.9 2.5 0.9Q2.4 0.9 2.3 1Q2.7 -0.1 3.1 -1.2Q3.4 -2.3 3.7 -3.3Q3.7 -3.4 3.7 -3.5Q3.7 -3.7 3.8 -3.9Q3.8 -4.2 3.8 -4.5Q3.9 -4.7 3.8 -4.9Q4 -5.2 4 -5.5Q4 -5.9 4 -6.3Q4 -6.5 4 -6.8Q4 -7.1 4 -7.4Q3.9 -7.7 3.7 -7.7Q3.8 -7.8 3.9 -7.8Q3.9 -7.9 4 -7.9Q4.2 -8.6 3.9 -9Q3.6 -9.4 3.3 -9.7Q3 -10 2.8 -10.2Q2.5 -10.5 2.7 -10.9Q2.9 -10.8 3.1 -10.7Q3.3 -10.7 3.4 -10.6Q3.7 -10.9 4.2 -11Q4.7 -11.1 5.2 -11.1Q5.3 -11.1 5.5 -11.1Q5.7 -11.1 5.8 -11.1Q6.9 -11.2 8 -11.3Q9.1 -11.3 10 -11.4Q10 -11.4 10 -11.5Q10 -11.5 10 -11.6Q10.2 -11.6 10.5 -11.5Q10.8 -11.5 11.2 -11.4Q11.5 -11.3 11.7 -11.2Q11.8 -11.1 12 -11.1Q12.2 -11.1 12.3 -11Q12.4 -11 12.5 -10.8Q12.6 -10.7 12.6 -10.5Q12.7 -10.3 12.7 -10.3Z", 15.0),
}

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
THEMES = {
    "cerejeira": dict(ink="#17110f", bark="#6b5a54", bud="#d9667a", label="#0f0f10",
                      petal=[("#fff3f4", "#f5b3bf"), ("#ffe3e7", "#ee8d9e"), ("#ffc9d1", "#e0566c"), ("#f8909f", "#c8102e")]),
    "cerejeira-dark": dict(ink="#cfc6c1", bark="#7d716b", bud="#e4576a", label="#e4e4e0",
                           petal=[("#fff6f7", "#f7bcc7"), ("#ffe6ea", "#f096a6"), ("#ffccd4", "#e4576a"), ("#fb93a2", "#d0142f")]),
}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
weeks{contributionDays{date weekday contributionLevel}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "sakura"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        raise SystemExit(f"GitHub recusou a consulta: {body['errors']}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[(d["date"], d["weekday"], LEVELS.index(d["contributionLevel"])) for d in w["contributionDays"]] for w in weeks]


WIDTH, HEIGHT, LEFT = 880, 330, 34


class Tree:
    """Galho desenhado sempre igual (semente fixa); só as flores mudam com os dados."""

    def __init__(self):
        self.rnd = random.Random(23)
        self.shapes, self.nodes, self.tips, self.grain = [], [], [], []
        pts = [(-12, 268), (40, 250), (88, 226), (128, 222), (176, 196), (232, 188), (276, 164), (338, 168), (392, 148),
               (450, 154), (508, 132), (566, 139), (622, 120), (684, 126), (738, 106), (796, 108), (846, 90)]
        pts = self.soften(pts)
        self.stroke(pts, 15, 1.6)
        for off in (-0.45, 0.1, 0.5):
            for a in range(0, len(pts) - 14, 11):
                seg = pts[a + self.rnd.randint(0, 4): a + 9]
                w = 15 * (1 - a / len(pts)) * off
                self.grain.append("M" + "L".join(f"{x:.1f} {y + w:.1f}" for x, y in seg))
        side = -1
        for k in range(5, len(pts) - 5, 6):
            f = k / len(pts)
            (x0, y0), (x1, y1) = pts[k - 1], pts[k]
            base = math.atan2(y1 - y0, x1 - x0)
            up = side < 0
            self.grow(x1, y1, base + side * self.rnd.uniform(0.75, 1.1), self.rnd.uniform(84, 118) if up else self.rnd.uniform(52, 76),
                      7.5 * (1 - f) + 2.6, 0, up)
            side = -side
        for x, y in pts[10::5]:
            self.nodes.append((x, y))

    def soften(self, pts):
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for k in range(4):
                f = k / 4
                g = f * f * (3 - 2 * f) * 0.6 + f * 0.4
                out.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * g + self.rnd.uniform(-1.1, 1.1)))
        return out + [pts[-1]]

    def stroke(self, pts, w0, w1):
        left, right = [], []
        for i, (x, y) in enumerate(pts):
            (ax, ay), (bx, by) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            m = math.hypot(bx - ax, by - ay) or 1
            w = (w0 + (w1 - w0) * (i / (len(pts) - 1)) ** 0.8) * self.rnd.uniform(0.86, 1.14) / 2
            nx, ny = -(by - ay) / m * w, (bx - ax) / m * w
            left.append(f"{x + nx:.1f} {y + ny:.1f}")
            right.append(f"{x - nx:.1f} {y - ny:.1f}")
        self.shapes.append("M" + "L".join(left + right[::-1]) + "Z")

    def grow(self, x, y, ang, length, w, depth, up):
        pts, step, side = [(x, y)], 9, self.rnd.choice((-1, 1))
        n = max(3, int(length / step))
        for i in range(1, n + 1):
            ang += self.rnd.uniform(-0.3, 0.3)
            goal = -0.95 if up else 0.42
            ang += (goal - ang) * 0.09
            x, y = x + math.cos(ang) * step, y + math.sin(ang) * step
            pts.append((x, y))
            if i > 1 and i % 2 == 0:
                self.nodes.append((x, y))
            if depth < 2 and i > 1 and i % 3 == 0 and i < n:
                self.grow(x, y, ang + side * self.rnd.uniform(0.6, 0.95), length * self.rnd.uniform(0.36, 0.52), w * 0.55, depth + 1, up)
                side = -side
        self.nodes.append((x, y))
        self.tips.append((x, y))
        self.stroke(pts, w, max(0.9, w * 0.28))


def place(weeks, nodes):
    """Prende cada dia com contribuição ao ponto livre do galho mais perto da sua semana."""
    free, out = list(nodes), []
    days = [(i, wd, lv) for i, w in enumerate(weeks) for _, wd, lv in w if lv]
    for i, wd, lv in sorted(days, key=lambda d: -d[2]):
        if not free:
            free = list(nodes)
        x = LEFT + i * (WIDTH - 2 * LEFT) / (len(weeks) - 1)
        best = min(free, key=lambda p: abs(p[0] - x) + abs(p[1] - (70 + wd * 24)) * 0.12)
        free.remove(best)
        out.append((best[0], best[1], lv, i))
    return sorted(out, key=lambda c: c[3])


def render(weeks, t):
    tree, rnd = Tree(), random.Random(5)
    labels, month = [], None
    for i, week in enumerate(weeks):
        m = int(week[0][0][5:7])
        if m != month:
            if month is not None or int(week[0][0][8:]) <= 14:
                cx = LEFT + i * (WIDTH - 2 * LEFT) / (len(weeks) - 1) - 8
                for ch in f"{m}月":
                    d, adv = GLYPHS[ch]
                    labels.append(f'<path transform="translate({cx:.1f} {HEIGHT - 8})" d="{d}"/>')
                    cx += adv
            month = m

    clusters, spots = [], []
    for x, y, level, i in place(weeks, tree.nodes):
        items = []
        n = 2 + level
        turn = rnd.uniform(0, 6.28)
        for k in range(n):
            a, r = turn + k * 6.283 / n, (7.5 + level * 1.1) * rnd.uniform(0.75, 1.1)
            s = (0.72 + level * 0.075) * rnd.uniform(0.85, 1.12)
            tilt = rnd.uniform(0.68, 1)
            items.append(
                f'<use href="#f{level}" transform="translate({math.cos(a) * r:.1f} {math.sin(a) * r:.1f}) '
                f'rotate({rnd.randint(0, 359)}) scale({s:.2f} {s * tilt:.2f})"/>'
            )
        items.append(f'<use href="#f{level}" transform="rotate({rnd.randint(0, 71)}) scale({0.85 + level * 0.09:.2f})"/>')
        clusters.append(f'<g transform="translate({x:.1f} {y:.1f})"><g class="f" style="animation-delay:{i * 0.08 - 8:.2f}s">{"".join(items)}</g></g>')
        spots.append((x, y, level))

    taken = [(x, y) for x, y, _ in spots]
    buds = "".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(1.7, 2.7):.1f}"/>'
        for x, y in tree.tips if all(math.hypot(x - a, y - b) > 14 for a, b in taken)
    )
    fall = []
    for _ in range(min(30, len(spots) * 3)):
        x, y, level = rnd.choice(spots)
        dur = rnd.uniform(8, 15)
        fall.append(
            f'<g transform="translate({x:.0f} {y:.0f})"><path class="p" fill="{t["petal"][min(level, 3) - 1][1]}" d="M0 0C-5-3-5-9-1.200-11L0-9.500L1.200-11C5-9 5-3 0 0Z" '
            f'style="--x:{rnd.randint(40, 190)}px;--y:{HEIGHT + 14 - y:.0f}px;--r:{rnd.randint(250, 900)}deg;'
            f'animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s"/></g>'
        )

    petal = "M0 0C-4.500-1.800-6.600-6.600-4-9.800C-3-11-1.600-11.300-.8-11L0-9.600L.8-11C1.600-11.300 3-11 4-9.800C6.600-6.600 4.500-1.800 0 0Z"
    defs = ""
    for k, (edge, core) in enumerate(t["petal"], 1):
        red = "#8f0a20" if k < 4 else "#5c0410"
        defs += (
            f'<radialGradient id="g{k}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="11.500"><stop offset=".12" stop-color="{core}"/><stop offset=".8" stop-color="{edge}"/></radialGradient>'
            f'<g id="f{k}"><g fill="url(#g{k})" stroke="{core}" stroke-width=".5">'
            + "".join(f'<path d="{petal}" transform="rotate({a})"/>' for a in range(0, 360, 72))
            + f'</g><path d="{"".join(f"M0 0L{math.sin(a) * 4.6:.1f} {-math.cos(a) * 4.6:.1f}" for a in [q * 0.785 + 0.3 for q in range(8)])}" stroke="{red}" stroke-width=".5"/>'
            + "".join(f'<circle cx="{math.sin(a) * 4.8:.1f}" cy="{-math.cos(a) * 4.8:.1f}" r=".75" fill="{red}"/>' for a in [q * 0.785 + 0.3 for q in range(8)])
            + "</g>"
        )
    title = "Contribuições do último ano: cada cacho de flores de cerejeira é um dia com contribuição"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="{title}"><title>{title}</title>
<style>.f{{animation:f 26s ease-in-out infinite backwards}}@keyframes f{{0%{{transform:scale(0) rotate(-50deg)}}5%{{transform:scale(1.1)}}7%,30%{{transform:none}}42%{{transform:rotate(5deg)}}54%{{transform:rotate(-4deg)}}66%{{transform:rotate(4deg)}}78%,95%{{transform:none}}100%{{transform:scale(0) rotate(40deg)}}}}
.p{{animation:p 9s linear infinite}}@keyframes p{{0%{{transform:none;opacity:0}}8%{{opacity:1}}85%{{opacity:1}}100%{{transform:translate(var(--x),var(--y)) rotate(var(--r));opacity:0}}}}
@media(prefers-reduced-motion:reduce){{.f{{animation:none}}.p{{display:none}}}}</style>
<defs>{defs}</defs>
<g fill="{t['label']}">{''.join(labels)}</g>
<path d="{''.join(tree.shapes)}" fill="{t['ink']}" stroke="{t['ink']}" stroke-width=".6" stroke-linejoin="round"/>
<path d="{''.join(tree.grain)}" fill="none" stroke="{t['bark']}" stroke-width=".9" stroke-linecap="round" opacity=".7"/>
<g fill="{t['bud']}">{buds}</g>
{''.join(clusters)}{''.join(fall)}
</svg>"""


def main():
    login, out = sys.argv[1], sys.argv[2]
    weeks = fetch(login, os.environ["GITHUB_TOKEN"])
    os.makedirs(out, exist_ok=True)
    for name, theme in THEMES.items():
        with open(os.path.join(out, f"{name}.svg"), "w", encoding="utf-8") as f:
            f.write(render(weeks, theme))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Simple test script for Plants vs Zombies game
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing Plants vs Zombies game...")

try:
    import pygame
    print("Pygame imported successfully")
    print("Pygame version:", pygame.__version__)

except ImportError:
    print("ERROR: Could not import pygame")
    print("Please install pygame with: pip install pygame")
    sys.exit(1)

try:
    from main import Game, Plant, Zombie, Bullet, Sun

    print("\nAll game classes imported successfully")

    # Test game initialization
    print("\nInitializing game...")
    game = Game()
    print("Game initialized successfully")

    print("\nGame state:")
    print("  Sun:", game.sun)
    print("  Score:", game.score)
    print("  Level:", game.level)

    # Test plant creation
    print("\nCreating plant...")
    plant = Plant(0, 0)
    print("Plant created at row 0, col 0")

    # Test zombie creation
    print("\nCreating zombie...")
    zombie = Zombie(2)
    print("Zombie created at row 2")

    # Test bullet creation
    print("\nCreating bullet...")
    bullet = Bullet(1, 100)
    print("Bullet created at row 1, x=100")

    print("\nAll tests passed!")
    print("You can now run the game with: python main.py")

except Exception as e:
    print("\nERROR:", e)
    import traceback
    traceback.print_exc()
    sys.exit(1)

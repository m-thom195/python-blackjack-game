import pygame
import sys
import random

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Blackjack")

# Colors
RED = (255, 0, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 128, 0) # For card background
BUTTON_COLOR = (50, 200, 50)
HOVER_COLOR = (70, 220, 70)

# Fonts
FONT = pygame.font.Font(None, 36)
BIG_FONT = pygame.font.Font(None, 72)

# Card dimensions (placeholder for now)
CARD_WIDTH = 70
CARD_HEIGHT = 100
CARD_BORDER_RADIUS = 5

class Card:
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank

    def __str__(self):
        return f"{self.rank} of {self.suit}"

    def get_value(self):
        if self.rank in ['J', 'Q', 'K']:
            return 10
        elif self.rank == 'A':
            return 11
        else:
            return int(self.rank)

class Deck:
    def __init__(self):
        self.cards = []
        self.build()
        self.shuffle()

    def build(self):
        suits = ['Hearts', 'Diamonds', 'Clubs', 'Spades']
        ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
        self.cards = [Card(suit, rank) for suit in suits for rank in ranks]

    def shuffle(self):
        random.shuffle(self.cards)

    def deal(self):
        if not self.cards:
            self.build()
            self.shuffle()
        return self.cards.pop()

class Hand:
    def __init__(self, dealer=False):
        self.cards = []
        self.value = 0
        self.dealer = dealer
        self.aces = 0

    def add_card(self, card):
        self.cards.append(card)
        self.value += card.get_value()
        if card.rank == 'A':
            self.aces += 1
        self.adjust_for_ace()

    def adjust_for_ace(self):
        while self.value > 21 and self.aces:
            self.value -= 10
            self.aces -= 1

    def get_cards(self):
        return self.cards

    def get_value(self):
        return self.value

    def clear(self):
        self.cards = []
        self.value = 0
        self.aces = 0
        self.busted = False # New attribute to track if hand busted

# --- Drawing Functions ---
def draw_text(text, font, color, surface, x, y, center=False):
    textobj = font.render(text, True, color)
    textrect = textobj.get_rect()
    if center:
        textrect.center = (x, y)
    else:
        textrect.topleft = (x, y)
    surface.blit(textobj, textrect)

def draw_card(surface, card, x, y, hidden=False):
    if hidden:
        # Draw a face-down card
        pygame.draw.rect(surface, BLACK, (x, y, CARD_WIDTH, CARD_HEIGHT), 0, CARD_BORDER_RADIUS)
        pygame.draw.rect(surface, WHITE, (x + 3, y + 3, CARD_WIDTH - 6, CARD_HEIGHT - 6), 0, CARD_BORDER_RADIUS)
        draw_text("?", BIG_FONT, BLACK, surface, x + CARD_WIDTH // 2, y + CARD_HEIGHT // 2, center=True)
    else:
        # Draw the card's face
        pygame.draw.rect(surface, WHITE, (x, y, CARD_WIDTH, CARD_HEIGHT), 0, CARD_BORDER_RADIUS)
        pygame.draw.rect(surface, BLACK, (x, y, CARD_WIDTH, CARD_HEIGHT), 1, CARD_BORDER_RADIUS) # Border

        rank_color = RED if card.suit in ['Hearts', 'Diamonds'] else BLACK
        draw_text(card.rank, FONT, rank_color, surface, x + 5, y + 5)
        # Simple suit representation (e.g., H for Hearts)
        draw_text(card.suit[0], FONT, rank_color, surface, x + CARD_WIDTH - FONT.size(card.suit[0])[0] - 5, y + CARD_HEIGHT - FONT.size(card.suit[0])[1] - 5)

def draw_hands(player_hand, dealer_hand, show_dealer_full_hand):
    # Clear previous drawings
    SCREEN.fill(RED)

    # Draw Dealer's Hand
    draw_text("DEALER'S HAND", FONT, BLACK, SCREEN, 50, 50)
    for i, card in enumerate(dealer_hand.get_cards()):
        if i == 0 and not show_dealer_full_hand:
            draw_card(SCREEN, card, 50 + i * (CARD_WIDTH + 10), 100, hidden=True)
        else:
            draw_card(SCREEN, card, 50 + i * (CARD_WIDTH + 10), 100)
    if show_dealer_full_hand:
        draw_text(f"Value: {dealer_hand.get_value()}", FONT, BLACK, SCREEN, 50, 220)
    else:
        # Displaying a value for the visible dealer card (second card in their hand, as the first is hidden)
        if len(dealer_hand.get_cards()) > 1:
            draw_text(f"Value: {dealer_hand.get_cards()[1].get_value()}", FONT, BLACK, SCREEN, 50, 220)


    # Draw Player's Hand
    draw_text("PLAYER'S HAND", FONT, BLACK, SCREEN, 50, 300)
    for i, card in enumerate(player_hand.get_cards()):
        draw_card(SCREEN, card, 50 + i * (CARD_WIDTH + 10), 350)
    draw_text(f"Value: {player_hand.get_value()}", FONT, BLACK, SCREEN, 50, 470)

def draw_button(surface, rect, color, text, font, text_color):
    pygame.draw.rect(surface, color, rect, 0, 5)
    pygame.draw.rect(surface, BLACK, rect, 2, 5) # Button border
    text_surface = font.render(text, True, text_color)
    text_rect = text_surface.get_rect(center=rect.center)
    surface.blit(text_surface, text_rect)

def main():
    game_deck = Deck()
    player_hand = Hand()
    dealer_hand = Hand(dealer=True)

    game_state = "waiting_to_deal" # States: waiting_to_deal, player_turn, dealer_turn, game_over
    message = "Press 'D' to Deal"

    running = True
    show_dealer_full_hand = False

    # Button definitions
    hit_button_rect = pygame.Rect(SCREEN_WIDTH - 200, SCREEN_HEIGHT - 100, 80, 40)
    stand_button_rect = pygame.Rect(SCREEN_WIDTH - 100, SCREEN_HEIGHT - 100, 80, 40)
    new_game_button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 75, SCREEN_HEIGHT - 70, 150, 50)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if game_state == "waiting_to_deal":
                    if event.key == pygame.K_d:
                        player_hand.clear()
                        dealer_hand.clear()
                        game_deck = Deck()
                        game_deck.shuffle()

                        player_hand.add_card(game_deck.deal())
                        dealer_hand.add_card(game_deck.deal())
                        player_hand.add_card(game_deck.deal())
                        dealer_hand.add_card(game_deck.deal())

                        show_dealer_full_hand = False
                        game_state = "player_turn"
                        message = "Hit (H) or Stand (S)?"
                elif game_state == "player_turn":
                    if event.key == pygame.K_h: # Hit
                        player_hand.add_card(game_deck.deal())
                        if player_hand.get_value() > 21:
                            game_state = "game_over"
                            message = "Player busts! Dealer wins! Press 'D' to Deal"
                            show_dealer_full_hand = True
                    elif event.key == pygame.K_s: # Stand
                        game_state = "dealer_turn"
                        message = "Dealer's turn..."
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Left click
                    if game_state == "player_turn":
                        if hit_button_rect.collidepoint(event.pos):
                            player_hand.add_card(game_deck.deal())
                            if player_hand.get_value() > 21:
                                game_state = "game_over"
                                message = "Player busts! Dealer wins! Press 'D' to Deal"
                                show_dealer_full_hand = True
                        elif stand_button_rect.collidepoint(event.pos):
                            game_state = "dealer_turn"
                            message = "Dealer's turn..."
                    if game_state == "game_over" or game_state == "waiting_to_deal":
                        if new_game_button_rect.collidepoint(event.pos):
                            player_hand.clear()
                            dealer_hand.clear()
                            game_deck = Deck()
                            game_deck.shuffle()

                            player_hand.add_card(game_deck.deal())
                            dealer_hand.add_card(game_deck.deal())
                            player_hand.add_card(game_deck.deal())
                            dealer_hand.add_card(game_deck.deal())

                            show_dealer_full_hand = False
                            game_state = "player_turn"
                            message = "Hit (H) or Stand (S)?"


        if game_state == "dealer_turn":
            show_dealer_full_hand = True
            # Dealer hits until 17 or more
            # Adding a small delay to visualize dealer's turn
            pygame.time.wait(1000) # Wait for 1 second before dealer's action starts

            while dealer_hand.get_value() < 17:
                dealer_hand.add_card(game_deck.deal())
                # Redraw to show new card
                draw_hands(player_hand, dealer_hand, show_dealer_full_hand)
                draw_text(message, BIG_FONT, BLACK, SCREEN, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30, center=True)
                draw_button(SCREEN, new_game_button_rect, BUTTON_COLOR, "New Game (D)", FONT, BLACK)
                if game_state == "player_turn": # This condition is technically false here, but included for completeness if game state logic changes
                    draw_button(SCREEN, hit_button_rect, BUTTON_COLOR, "Hit (H)", FONT, BLACK)
                    draw_button(SCREEN, stand_button_rect, BUTTON_COLOR, "Stand (S)", FONT, BLACK)
                pygame.display.flip()
                pygame.time.wait(1000) # Wait for a second to show dealer's cards

            # Determine winner
            player_value = player_hand.get_value()
            dealer_value = dealer_hand.get_value()

            if dealer_value > 21:
                message = "Dealer busts! Player wins! Press 'New Game' or 'D'"
            elif player_value > 21: # Should have been caught earlier, but for safety
                message = "Player busts! Dealer wins! Press 'New Game' or 'D'"
            elif player_value > dealer_value:
                message = "Player wins! Press 'New Game' or 'D'"
            elif dealer_value > player_value:
                message = "Dealer wins! Press 'New Game' or 'D'"
            else:
                message = "Push! It's a tie! Press 'New Game' or 'D'"

            game_state = "game_over"

        # Drawing everything
        draw_hands(player_hand, dealer_hand, show_dealer_full_hand)
        draw_text(message, BIG_FONT, BLACK, SCREEN, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30, center=True)

        # Draw buttons if in player_turn or game_over state
        if game_state == "player_turn":
            draw_button(SCREEN, hit_button_rect, BUTTON_COLOR, "Hit (H)", FONT, BLACK)
            draw_button(SCREEN, stand_button_rect, BUTTON_COLOR, "Stand (S)", FONT, BLACK)
        elif game_state == "game_over" or game_state == "waiting_to_deal":
            draw_button(SCREEN, new_game_button_rect, BUTTON_COLOR, "New Game (D)", FONT, BLACK)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
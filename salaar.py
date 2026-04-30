from pkbot.actions import ActionFold, ActionCall, ActionCheck, ActionRaise, ActionBid
from pkbot.states import GameInfo, PokerState
from pkbot.base import BaseBot
from pkbot.runner import parse_args, run_bot

from treys import Card, Evaluator, Deck
import random

RANK_VAL = {
    '2': 2, '3': 3, '4': 4, '5': 5, '6': 6,
    '7': 7, '8': 8, '9': 9, 'T': 10, 'J': 11,
    'Q': 12, 'K': 13, 'A': 14
}

EQUITY_TABLE = {
    'AA': 0.852, 'KK': 0.824, 'QQ': 0.799, 'JJ': 0.774, 'TT': 0.750,
    '99': 0.716, '88': 0.687, '77': 0.657, '66': 0.627, '55': 0.596,
    '44': 0.562, '33': 0.528, '22': 0.493,
    'AKs': 0.670, 'AQs': 0.661, 'AJs': 0.654, 'ATs': 0.647, 'A9s': 0.630,
    'A8s': 0.620, 'A7s': 0.611, 'A6s': 0.599, 'A5s': 0.599, 'A4s': 0.589,
    'A3s': 0.580, 'A2s': 0.570,
    'KQs': 0.634, 'KJs': 0.626, 'KTs': 0.618, 'K9s': 0.600, 'K8s': 0.585,
    'K7s': 0.575, 'K6s': 0.563, 'K5s': 0.552, 'K4s': 0.540, 'K3s': 0.530,
    'K2s': 0.520,
    'QJs': 0.603, 'QTs': 0.594, 'Q9s': 0.575, 'Q8s': 0.559, 'Q7s': 0.542,
    'Q6s': 0.530, 'Q5s': 0.518, 'Q4s': 0.506, 'Q3s': 0.495, 'Q2s': 0.484,
    'JTs': 0.575, 'J9s': 0.555, 'J8s': 0.537, 'J7s': 0.520, 'J6s': 0.502,
    'J5s': 0.490, 'J4s': 0.478, 'J3s': 0.466, 'J2s': 0.455,
    'T9s': 0.540, 'T8s': 0.520, 'T7s': 0.501, 'T6s': 0.482, 'T5s': 0.462,
    'T4s': 0.450, 'T3s': 0.437, 'T2s': 0.425,
    '98s': 0.506, '97s': 0.485, '96s': 0.465, '95s': 0.445, '94s': 0.423,
    '93s': 0.410, '92s': 0.398,
    '87s': 0.473, '86s': 0.452, '85s': 0.432, '84s': 0.410, '83s': 0.387,
    '82s': 0.375,
    '76s': 0.443, '75s': 0.421, '74s': 0.399, '73s': 0.375, '72s': 0.351,
    '65s': 0.415, '64s': 0.392, '63s': 0.368, '62s': 0.344,
    '54s': 0.393, '53s': 0.368, '52s': 0.344, '43s': 0.353, '42s': 0.327,
    '32s': 0.323,
    'AKo': 0.653, 'AQo': 0.644, 'AJo': 0.636, 'ATo': 0.627, 'A9o': 0.609,
    'A8o': 0.598, 'A7o': 0.586, 'A6o': 0.573, 'A5o': 0.573, 'A4o': 0.562,
    'A3o': 0.551, 'A2o': 0.540,
    'KQo': 0.614, 'KJo': 0.605, 'KTo': 0.596, 'K9o': 0.576, 'K8o': 0.559,
    'K7o': 0.547, 'K6o': 0.533, 'K5o': 0.521, 'K4o': 0.508, 'K3o': 0.496,
    'K2o': 0.484,
    'QJo': 0.581, 'QTo': 0.571, 'Q9o': 0.550, 'Q8o': 0.532, 'Q7o': 0.513,
    'Q6o': 0.499, 'Q5o': 0.486, 'Q4o': 0.473, 'Q3o': 0.460, 'Q2o': 0.448,
    'JTo': 0.551, 'J9o': 0.529, 'J8o': 0.509, 'J7o': 0.490, 'J6o': 0.470,
    'J5o': 0.456, 'J4o': 0.442, 'J3o': 0.429, 'J2o': 0.416,
    'T9o': 0.513, 'T8o': 0.491, 'T7o': 0.470, 'T6o': 0.449, 'T5o': 0.427,
    'T4o': 0.413, 'T3o': 0.398, 'T2o': 0.384,
    '98o': 0.477, '97o': 0.454, '96o': 0.432, '95o': 0.409, '94o': 0.385,
    '93o': 0.370, '92o': 0.356,
    '87o': 0.442, '86o': 0.419, '85o': 0.396, '84o': 0.372, '83o': 0.347,
    '82o': 0.332,
    '76o': 0.411, '75o': 0.386, '74o': 0.362, '73o': 0.336, '72o': 0.310,
    '65o': 0.381, '64o': 0.356, '63o': 0.330, '62o': 0.304,
    '54o': 0.358, '53o': 0.330, '52o': 0.304, '43o': 0.318, '42o': 0.289,
    '32o': 0.285,
}

class Player(BaseBot):
    def __init__(self) -> None:
        self.evaluator = Evaluator()
        self.stats = {
            'hands_played': 0,
            'recent_folds': [],
            'recent_aggro': [],
            'opp_type': 'standard'
        }
        self.i_folded = False
        self.faced_aggro_this_hand = False

    def on_hand_start(self, game_info: GameInfo, state: PokerState) -> None:
        self.stats['hands_played'] += 1
        self.i_folded = False
        self.faced_aggro_this_hand = False

    def on_hand_end(self, game_info: GameInfo, state: PokerState) -> None:
        # 1. Track opponent folds safely
        # Catches pre-flop, flop, turn, AND river folds without counting showdown wins.
        opp_went_to_showdown = len(state.opp_hand) > 0 if hasattr(state, 'opp_hand') and state.opp_hand else False
        
        if not self.i_folded and not opp_went_to_showdown and state.payoff > 0:
            self.stats['recent_folds'].append(1)
        else:
            self.stats['recent_folds'].append(0)

        # 2. Track aggression
        self.stats['recent_aggro'].append(1 if self.faced_aggro_this_hand else 0)

        # Rolling 50-hand window
        if len(self.stats['recent_folds']) > 50:
            self.stats['recent_folds'].pop(0)
            self.stats['recent_aggro'].pop(0)

        # 3. 2D classification (requires 20-hand sample)
        if len(self.stats['recent_folds']) >= 20:
            fold_rate = sum(self.stats['recent_folds']) / len(self.stats['recent_folds'])
            aggro_rate = sum(self.stats['recent_aggro']) / len(self.stats['recent_aggro'])

            if fold_rate > 0.45:
                self.stats['opp_type'] = 'nit'
            elif aggro_rate > 0.55:
                self.stats['opp_type'] = 'maniac'
            elif fold_rate < 0.25:
                self.stats['opp_type'] = 'station'
            else:
                self.stats['opp_type'] = 'standard'
        else:
            self.stats['opp_type'] = 'standard'

    def _clamp_raise(self, amount, state):
        if not state.can_act(ActionRaise):
            return None
        lo, hi = state.raise_bounds
        return max(lo, min(int(amount), hi))

    def _preflop_key(self, hand):
        r1, s1 = hand[0][0], hand[0][1]
        r2, s2 = hand[1][0], hand[1][1]
        hi, lo = (r1, r2) if RANK_VAL[r1] >= RANK_VAL[r2] else (r2, r1)
        if hi == lo: return hi + lo
        return hi + lo + ('s' if s1 == s2 else 'o')

    def _preflop_equity(self, hand):
        return EQUITY_TABLE.get(self._preflop_key(hand), 0.40)

    def _is_wet_board(self, board):
        if len(board) < 3: return False
        suits = [c[1] for c in board]
        ranks = sorted([RANK_VAL[c[0]] for c in board])
        max_suit = max([suits.count(s) for s in set(suits)])
        if max_suit >= 2: return True
        for i in range(len(ranks) - 2):
            if ranks[i+2] - ranks[i] <= 4: return True
        return False

    def _mc_postflop_equity(self, my_hand, board, opp_known=None, sims=150):
        try:
            my_cards = [Card.new(c) for c in my_hand]
            board_cards = [Card.new(c) for c in board]
            known_set = set(my_cards + board_cards)
            if opp_known:
                opp_card = Card.new(opp_known)
                known_set.add(opp_card)

            deck = Deck()
            remaining = [c for c in deck.cards if c not in known_set]
            cards_to_deal_board = 5 - len(board_cards)

            wins = ties = 0
            for _ in range(sims):
                if opp_known:
                    draw = random.sample(remaining, cards_to_deal_board + 1)
                    sim_board = board_cards + draw[:cards_to_deal_board]
                    sim_opp_hand = [opp_card, draw[-1]]
                else:
                    draw = random.sample(remaining, cards_to_deal_board + 2)
                    sim_board = board_cards + draw[:cards_to_deal_board]
                    sim_opp_hand = draw[-2:]

                my_score = self.evaluator.evaluate(sim_board, my_cards)
                opp_score = self.evaluator.evaluate(sim_board, sim_opp_hand)

                if my_score < opp_score: wins += 1
                elif my_score == opp_score: ties += 1
            return (wins + ties * 0.5) / sims
        except Exception:
            return 0.50

    def get_move(self, game_info: GameInfo, state: PokerState):
        action = self._calculate_move(game_info, state)
        if isinstance(action, ActionFold):
            self.i_folded = True
        return action

    def _calculate_move(self, game_info: GameInfo, state: PokerState):
        street = state.street
        pot = state.pot
        cost = state.cost_to_call
        min_to, max_to = state.raise_bounds if state.can_act(ActionRaise) else (0, 0)
        opp_type = self.stats['opp_type']

        # Record aggression
        if cost > 0:
            self.faced_aggro_this_hand = True

        # ====================== PREFLOP ======================
        if street == 'pre-flop':
            eq = self._preflop_equity(state.my_hand)

            if pot == 30:
                steal_threshold = 0.30 if opp_type == 'nit' else 0.52
                if eq >= steal_threshold and state.can_act(ActionRaise):
                    r = self._clamp_raise(max(min_to, 60), state)
                    if r: return ActionRaise(r)
                if eq >= 0.38 and state.can_act(ActionCall): return ActionCall()
                return ActionFold() if state.can_act(ActionFold) else ActionCheck()

            elif pot == 40:
                if eq >= 0.58 and state.can_act(ActionRaise):
                    r = self._clamp_raise(max(min_to, 60), state)
                    if r: return ActionRaise(r)
                return ActionCheck() if state.can_act(ActionCheck) else ActionCall()

            elif cost > 80:
                if eq >= 0.70 and state.can_act(ActionRaise):
                    r = self._clamp_raise(max_to, state)
                    if r: return ActionRaise(r)
                if eq >= 0.55 and state.can_act(ActionCall):
                    return ActionCall()
                return ActionFold() if state.can_act(ActionFold) else ActionCheck()

            else:
                if eq >= 0.65 and state.can_act(ActionRaise):
                    r = self._clamp_raise(max(min_to, int(pot * 2.5)), state)
                    if r: return ActionRaise(r)

                # Polarized 3-bet bluff at 5% frequency
                if 0.50 <= eq < 0.58 and state.can_act(ActionRaise) and random.random() < 0.05:
                    r = self._clamp_raise(max(min_to, 188), state)
                    if r: return ActionRaise(r)

                if eq >= 0.58 and state.can_act(ActionCall):
                    return ActionCall()
                return ActionFold() if state.can_act(ActionFold) else ActionCheck()

        # ====================== AUCTION ======================
        if street == 'auction':
            if state.board:
                eq = self._mc_postflop_equity(state.my_hand, state.board, opp_known=None, sims=300)
            else:
                eq = self._preflop_equity(state.my_hand)

            # NEW: Extortion Trap - ALWAYS bid 1500-2000 if equity > 0.8
            if eq > 0.80:
                return ActionBid(min(random.randint(1500, 2000), state.my_chips))

            # Nuke now capped at my_chips // 3 same as standard path
            can_nuke = opp_type in ['standard', 'nit']
            if can_nuke and eq > 0.65 and random.random() < 0.50:
                nuke_bid = random.randint(1000, 1500)
                return ActionBid(min(nuke_bid, state.my_chips // 3, state.my_chips))

            # Standard scaled strategy
            r1, r2 = RANK_VAL[state.my_hand[0][0]], RANK_VAL[state.my_hand[1][0]]
            hi = max(r1, r2)
            is_pair = (r1 == r2)

            if state.board:
                if eq > 0.70:
                    base = random.randint(70, 90)
                elif eq > 0.55:
                    base = random.randint(45, 65)
                elif eq > 0.40:
                    base = random.randint(22, 35)
                else:
                    base = random.randint(15, 21)
            else:
                if is_pair or hi == 13:
                    base = random.randint(45, 65)
                elif hi >= 10 or hi == 14:
                    base = random.randint(22, 35)
                else:
                    base = random.randint(15, 21)

            scale = pot / 20.0
            bid = max(int(base * scale), base)

            # Raised hard cap from 200 to 800 so large-pot auctions aren't trivially beaten
            bid = min(bid, state.my_chips // 3, 800)
            return ActionBid(max(0, bid))

        # ====================== POST-FLOP INITIALIZATION ======================
        revealed = state.opp_revealed_cards
        won_auction = False
        opp_known = None

        if len(revealed) > 0:
            clean_rev = revealed[0].strip()
            clean_my = [c.strip() for c in state.my_hand]
            if clean_rev not in clean_my:
                won_auction = True
                opp_known = clean_rev

        # Raised lost auction sims from 50 to 150 for reliable decisions
        sims_count = 300

        # Treys hand rank check (1=best, 8=pair, 9=high card)
        my_rank = 9
        if len(state.board) >= 3:
            try:
                b_cards = [Card.new(c) for c in state.board]
                h_cards = [Card.new(c) for c in state.my_hand]
                my_score = self.evaluator.evaluate(b_cards, h_cards)
                my_rank = self.evaluator.get_rank_class(my_score)
            except:
                my_rank = 9

        # ====================== LOST AUCTION ======================
        if not won_auction:
            if cost > 0:
                blind_eq = self._mc_postflop_equity(
                    state.my_hand, state.board, opp_known=None, sims=sims_count)
                # my_rank <= 8 includes pairs
                if blind_eq > 0.65 and my_rank <= 8:
                    if state.can_act(ActionCall): return ActionCall()
                return ActionFold() if state.can_act(ActionFold) else ActionCheck()
            else:
                return ActionCheck() if state.can_act(ActionCheck) else ActionFold()

        # ====================== WON AUCTION ======================
        eq = self._mc_postflop_equity(
            state.my_hand, state.board, opp_known, sims=500)

        wet_board = self._is_wet_board(state.board)
        # Wet board → charge draws → bet BIGGER (1.3x)
        # Dry board → bet normal (1.0x)
        texture_mult = 1.3 if wet_board else 1.0

        if cost == 0:
            if state.can_act(ActionRaise):
                if opp_type == 'station':
                    if eq > 0.70:
                        r = self._clamp_raise(int(pot * 2.5 * texture_mult), state)
                        if r: return ActionRaise(r)
                    elif eq > 0.55:
                        r = self._clamp_raise(int(pot * 1.5 * texture_mult), state)
                        if r: return ActionRaise(r)
                else:
                    if eq > 0.70:
                        r = self._clamp_raise(int(pot * 1.5 * texture_mult), state)
                        if r: return ActionRaise(r)
                    elif eq > 0.55:
                        r = self._clamp_raise(int(pot * 0.75 * texture_mult), state)
                        if r: return ActionRaise(r)

                # Wallhack continuation bet
                try:
                    opp_rank = RANK_VAL[opp_known[0]]
                except:
                    opp_rank = 14

                if opp_rank <= 9 and eq > 0.35 and random.random() < 0.60:
                    r = self._clamp_raise(int(pot * 0.50), state)
                    if r: return ActionRaise(r)

            return ActionCheck() if state.can_act(ActionCheck) else ActionFold()

        # Scenario B: facing a bet
        else:
            is_huge_bet = cost > 150 or (cost > pot * 0.60)
            is_small_bet = cost <= (pot * 0.33)

            # Never call a massive bet with just a pair
            if is_huge_bet and my_rank >= 8:
                return ActionFold() if state.can_act(ActionFold) else ActionCheck()

            # Raising logic
            if state.can_act(ActionRaise):
                if is_huge_bet:
                    if eq > 0.75 and my_rank <= 4:
                        r = self._clamp_raise(max_to, state)
                        if r: return ActionRaise(r)
                else:
                    if eq > 0.60:
                        r = self._clamp_raise(int(pot * 2) + cost, state)
                        if r: return ActionRaise(r)

            # Tiered calling matrix
            if is_huge_bet:
                if opp_type == 'station':   required_eq_to_call = 0.70
                elif opp_type == 'maniac':  required_eq_to_call = 0.55
                else:                       required_eq_to_call = 0.60
            elif is_small_bet:
                if opp_type == 'nit':       required_eq_to_call = 0.55
                elif opp_type == 'maniac':  required_eq_to_call = 0.35
                else:                       required_eq_to_call = 0.45
            else:
                if opp_type == 'nit':       required_eq_to_call = 0.62
                elif opp_type == 'maniac':  required_eq_to_call = 0.45
                else:                       required_eq_to_call = 0.52

            if eq >= required_eq_to_call:
                if state.can_act(ActionCall): return ActionCall()

            return ActionFold() if state.can_act(ActionFold) else ActionCheck()


if __name__ == '__main__':
    run_bot(Player(), parse_args())
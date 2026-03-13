from __future__ import annotations

import random
from dataclasses import dataclass, field


INTRO = """
==========================================
        NEON BREACH: TERMINAL RUN
==========================================
Megacorp Helix Dynamics locked the city down.
You are the last runner reckless enough to hit
their data fortress from the inside.

Survive 5 zones, grow stronger, and crack the core.
No second chances. Only style.
"""


ARCHETYPES = {
    "1": {
        "name": "Ghost",
        "hp": 90,
        "max_hp": 90,
        "attack": 12,
        "shield": 2,
        "credits": 40,
        "patches": 2,
        "hacks": 2,
        "crit_bonus": 0.18,
        "desc": "High crit chance and extra hacks.",
    },
    "2": {
        "name": "Vanguard",
        "hp": 110,
        "max_hp": 110,
        "attack": 14,
        "shield": 4,
        "credits": 30,
        "patches": 2,
        "hacks": 1,
        "crit_bonus": 0.08,
        "desc": "Tough and steady with strong defense.",
    },
    "3": {
        "name": "Cipher",
        "hp": 100,
        "max_hp": 100,
        "attack": 11,
        "shield": 3,
        "credits": 55,
        "patches": 3,
        "hacks": 2,
        "crit_bonus": 0.1,
        "desc": "Flexible operator with more resources.",
    },
}


ZONE_NAMES = [
    "Rain-Slick Alley",
    "Signal Market",
    "Maglev Rooftops",
    "Vault Perimeter",
    "Helix Core",
]


ENEMY_TYPES = [
    ("Patrol Drone", 28, 8, 0),
    ("Shock Hound", 36, 10, 1),
    ("Pulse Guard", 46, 12, 2),
    ("Sentinel Walker", 58, 14, 2),
    ("Blacksite Hunter", 72, 16, 3),
]


@dataclass
class Player:
    name: str
    hp: int
    max_hp: int
    attack: int
    shield: int
    credits: int
    patches: int
    hacks: int
    crit_bonus: float
    zone: int = 1
    score: int = 0
    relics: list[str] = field(default_factory=list)

    def alive(self) -> bool:
        return self.hp > 0

    def heal(self, amount: int) -> int:
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old_hp

    def take_damage(self, amount: int) -> int:
        damage = max(0, amount - self.shield)
        self.hp -= damage
        return damage

    def attack_roll(self, boosted: bool = False) -> tuple[int, bool]:
        base = random.randint(self.attack - 2, self.attack + 4)
        crit = random.random() < 0.15 + self.crit_bonus
        if crit:
            base += random.randint(6, 10)
        if boosted:
            base += 6
        return max(1, base), crit


@dataclass
class Enemy:
    name: str
    hp: int
    attack: int
    armor: int

    def alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, amount: int) -> int:
        damage = max(1, amount - self.armor)
        self.hp -= damage
        return damage

    def attack_roll(self) -> int:
        return random.randint(self.attack - 2, self.attack + 3)


def choose(prompt: str, options: dict[str, str]) -> str:
    while True:
        print(prompt)
        for key, label in options.items():
            print(f"  {key}. {label}")
        choice = safe_input("> ").lower()
        if choice in options:
            return choice
        print("Invalid input. Pick one of the listed options.\n")


def safe_input(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print("\nInput closed. Disconnecting from the run.")
        raise SystemExit(0)


def make_player() -> Player:
    print(INTRO)
    print("Choose your runner:\n")
    for key, data in ARCHETYPES.items():
        print(f"{key}. {data['name']}: {data['desc']}")
        print(
            f"   HP {data['max_hp']} | ATK {data['attack']} | "
            f"Shield {data['shield']} | Credits {data['credits']}"
        )
    choice = choose("", {"1": "Ghost", "2": "Vanguard", "3": "Cipher"})
    data = ARCHETYPES[choice]
    return Player(
        name=data["name"],
        hp=data["hp"],
        max_hp=data["max_hp"],
        attack=data["attack"],
        shield=data["shield"],
        credits=data["credits"],
        patches=data["patches"],
        hacks=data["hacks"],
        crit_bonus=data["crit_bonus"],
    )


def print_status(player: Player) -> None:
    relics = ", ".join(player.relics) if player.relics else "None"
    print("\n------------------------------------------")
    print(
        f"Zone {player.zone}/5 | {ZONE_NAMES[player.zone - 1]} | "
        f"Runner: {player.name}"
    )
    print(
        f"HP {player.hp}/{player.max_hp} | ATK {player.attack} | "
        f"Shield {player.shield} | Credits {player.credits}"
    )
    print(f"Patches {player.patches} | Hacks {player.hacks} | Relics {relics}")
    print("------------------------------------------")


def create_enemy(zone: int) -> Enemy:
    name, hp, attack, armor = random.choice(ENEMY_TYPES[: min(zone + 1, len(ENEMY_TYPES))])
    scale = zone * 4
    if zone == 5:
        return Enemy("Helix Warden", 105, 18, 4)
    return Enemy(name, hp + scale, attack + zone, armor + (zone // 2))


def reward_player(player: Player, enemy: Enemy) -> None:
    credits = random.randint(16, 28) + player.zone * 4
    player.credits += credits
    player.score += 20 + player.zone * 10
    print(f"You scrap {enemy.name} and recover {credits} credits.")

    loot_roll = random.random()
    if loot_roll < 0.3:
        player.attack += 1
        print("Upgrade found: your weapon output rises by 1.")
    elif loot_roll < 0.55:
        player.max_hp += 6
        player.hp += 6
        print("You install a biofiber plate. Max HP rises by 6.")
    elif loot_roll < 0.75:
        player.shield += 1
        print("You slot a shield mod. Defense rises by 1.")
    elif loot_roll < 0.9:
        player.patches += 1
        print("You recover a nano patch.")
    else:
        player.hacks += 1
        print("You steal a one-use breach script.")


def combat(player: Player, enemy: Enemy) -> bool:
    print(f"\nCombat start: {enemy.name} intercepts you.")
    boosted = False

    while player.alive() and enemy.alive():
        print(
            f"\n{player.name}: {player.hp}/{player.max_hp} HP | "
            f"{enemy.name}: {max(enemy.hp, 0)} HP"
        )
        action = choose(
            "Choose your move:",
            {
                "a": "Attack",
                "f": "Focus (+damage next turn)",
                "p": "Use patch",
                "h": "Run hack",
            },
        )

        if action == "a":
            damage, crit = player.attack_roll(boosted=boosted)
            dealt = enemy.take_damage(damage)
            boosted = False
            crit_text = " Critical strike!" if crit else ""
            print(f"You hit for {dealt} damage.{crit_text}")
        elif action == "f":
            boosted = True
            print("You steady your aim and prime your next burst.")
        elif action == "p":
            if player.patches <= 0:
                print("No patches left.")
                continue
            player.patches -= 1
            healed = player.heal(random.randint(16, 28))
            boosted = False
            print(f"Patch applied. You recover {healed} HP.")
        elif action == "h":
            if player.hacks <= 0:
                print("No breach scripts left.")
                continue
            player.hacks -= 1
            damage = random.randint(16, 30) + player.zone * 2
            dealt = enemy.take_damage(damage)
            boosted = False
            print(f"Your script melts circuits for {dealt} damage.")

        if not enemy.alive():
            break

        enemy_damage = enemy.attack_roll()
        taken = player.take_damage(enemy_damage)
        print(f"{enemy.name} strikes back for {taken} damage.")

    if player.alive():
        reward_player(player, enemy)
        return True

    print("\nYour visor cracks, the feed goes dark, and Helix wins this round.")
    return False


def safehouse_event(player: Player) -> None:
    print("\nA hidden safehouse flickers to life behind a false wall.")
    choice = choose(
        "How do you use this moment?",
        {
            "1": "Rest and heal",
            "2": "Tune gear (+1 attack)",
            "3": "Reinforce shield (+1 defense)",
        },
    )
    if choice == "1":
        healed = player.heal(24 + player.zone * 3)
        print(f"You patch yourself up and recover {healed} HP.")
    elif choice == "2":
        player.attack += 1
        print("You recalibrate your weapon. Attack rises by 1.")
    else:
        player.shield += 1
        print("Your armor mesh hardens. Shield rises by 1.")


def black_market_event(player: Player) -> None:
    print("\nA black-market vendor hisses from behind mirrored glass.")
    while True:
        print(
            f"Credits: {player.credits} | "
            "1) Patch 20c  2) Hack 24c  3) Weapon +1 for 45c  4) Leave"
        )
        choice = safe_input("> ")
        if choice == "1":
            if player.credits < 20:
                print("Not enough credits.")
                continue
            player.credits -= 20
            player.patches += 1
            print("You buy a nano patch.")
        elif choice == "2":
            if player.credits < 24:
                print("Not enough credits.")
                continue
            player.credits -= 24
            player.hacks += 1
            print("You buy a breach script.")
        elif choice == "3":
            if player.credits < 45:
                print("Not enough credits.")
                continue
            player.credits -= 45
            player.attack += 1
            print("The vendor upgrades your weapon.")
        elif choice == "4":
            print("You vanish before the vendor changes their mind.")
            return
        else:
            print("The vendor stares silently. That was not a valid order.")


def data_cache_event(player: Player) -> None:
    print("\nYou discover a sealed data cache with a risky bypass prompt.")
    guess = choose(
        "Pick a signal pattern:",
        {"r": "Red channel", "b": "Blue channel", "g": "Gold channel"},
    )
    correct = random.choice(["r", "b", "g"])
    if guess == correct:
        reward = random.choice(["credits", "relic", "heal"])
        if reward == "credits":
            amount = 35 + player.zone * 5
            player.credits += amount
            print(f"Jackpot. You pull {amount} credits from cold storage.")
        elif reward == "relic":
            relic = random.choice(
                ["Nightglass Lens", "Reflex Coil", "Quantum Thread", "Static Charm"]
            )
            if relic not in player.relics:
                player.relics.append(relic)
                player.score += 15
                if relic == "Nightglass Lens":
                    player.crit_bonus += 0.05
                elif relic == "Reflex Coil":
                    player.attack += 1
                elif relic == "Quantum Thread":
                    player.max_hp += 8
                    player.hp += 8
                elif relic == "Static Charm":
                    player.shield += 1
                print(f"You secure relic: {relic}.")
            else:
                player.credits += 20
                print("Duplicate relic, but it resells for 20 credits.")
        else:
            healed = player.heal(18 + player.zone * 4)
            player.hacks += 1
            print(f"Medical data restores {healed} HP and grants 1 hack.")
    else:
        damage = player.take_damage(12 + player.zone * 2)
        print(f"Alarm! Countermeasures burn you for {damage} damage.")


def zone_event(player: Player) -> bool:
    event = random.choices(
        ["combat", "safehouse", "market", "cache"],
        weights=[45, 20, 15, 20],
        k=1,
    )[0]
    if player.zone == 5:
        event = "combat"

    if event == "combat":
        return combat(player, create_enemy(player.zone))
    if event == "safehouse":
        safehouse_event(player)
        return player.alive()
    if event == "market":
        black_market_event(player)
        return player.alive()

    data_cache_event(player)
    return player.alive()


def final_summary(player: Player, victory: bool) -> None:
    print("\n==========================================")
    if victory:
        print("HELIX CORE BREACHED")
        print("You ghost the city grid with the data in hand.")
    else:
        print("RUN ENDED")
        print("The city will remember the sparks you left behind.")
    print("==========================================")
    print(f"Runner: {player.name}")
    print(f"Zones cleared: {player.zone - (0 if victory else 1)}")
    print(f"Final HP: {max(player.hp, 0)}/{player.max_hp}")
    print(f"Attack: {player.attack} | Shield: {player.shield}")
    print(f"Credits left: {player.credits}")
    print(f"Relics found: {len(player.relics)}")
    print(f"Score: {player.score + player.credits + len(player.relics) * 10}")


def play_game() -> None:
    while True:
        player = make_player()
        victory = False

        while player.alive() and player.zone <= 5:
            print_status(player)
            if not zone_event(player):
                break
            if player.zone == 5 and player.alive():
                victory = True
                player.score += 100
                break
            player.zone += 1

        final_summary(player, victory)

        again = choose("\nRun it back?", {"y": "Yes", "n": "No"})
        if again == "n":
            print("Connection closed.")
            return


if __name__ == "__main__":
    play_game()

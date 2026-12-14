class Character:
    def __init__(self, name, power):
        self.name = name
        self.power = power
        self.hp = 100

    def attack(self,target):
        if not self.is_alive() or not target.is_alive():
            return
        target.hp = max(0,target.hp - self.power)
        print(self.name,"공격!")
        print(target.name, "체력 : ", target.hp)

    def heal(self):
        if self.is_alive():
            self.hp = min(100, self.hp + 20)

    def is_alive(self):
        return self.hp > 0

    def show_status(self):
        print("이름 : ", self.name)
        print("체력 : ", self.hp)
        print("공격력 : ", self.power)
        print("*" * 30)



# charA = Character("홍길동",20)
# charA.heal()
# charA.show_status()


player = Character("용사",20)
monster = Character("오크",15)
print("=" * 30)
player.attack(monster)
print("=" * 30)

monster.attack(player)
print("="*30)

player.heal()
print("="*30)

player.show_status()
monster.show_status()
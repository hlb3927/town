import math


class World:
    def __init__(self):
        self.day = 1
        self.asked_today = False
        self.returned_today = False


class Carpenter:
    def __init__(self):
        self.trust = 1
        self.player_action = "return_cart"
        self.money = 2
        self.furniture_stock = 0
        self.car_holder = "carpenter"
        self.wood_stock = 0
        self.furniture_price = 2

    def record_promise(self, kept: bool, streak_days: int):
        if kept:
            gain = math.sqrt(streak_days) - math.sqrt(streak_days - 1)
            self.trust += gain
        else:
            loss = 2 * streak_days - 1
            self.trust -= loss

    def decide_loan(self):#根据信任与是否有车决定是否借出
        if self.can_lend() :
            return "lend_cart"
        else:
            return "keep_cart"

    def return_cart(self,kept:bool):#玩家是否归还车
        if kept:
            self.player_action = "return_cart"
        else:
            self.player_action = "keep_cart"

    def can_lend(self):
        return self.trust > 0

    def buy_wood(self,woodcutter):
        if self.car_holder == "carpenter" and woodcutter.wood_stock > 0:
            can_hold = min(woodcutter.wood_stock,2)
            can_buy = min((self.money)//(woodcutter.wood_price),can_hold)
            self.money -= can_buy*(woodcutter.wood_price)
            woodcutter.money += can_buy*(woodcutter.wood_price)
            self.wood_stock += can_buy
            woodcutter.wood_stock -= can_buy

            return can_buy > 0

        else:
            return False

    def make_furniture(self):
        if self.wood_stock > 0:
            self.furniture_stock += 1
            self.wood_stock -= 1
            return True
        else:
            return False


class WoodCutter:
    def __init__(self):
        self.worktimes = 0
        self.wood_stock = 0
        self.money = 0
        self.wood_price = 1

    def work_morning(self):
        self.worktimes += 1
        self.wood_stock += 2
        return True


class Merchant:
    def __init__(self):
        self.today_purchased = 0
        self.money = 10
        self.furniture_stock = 0

    def buy_furniture(self,carpenter,world):
        self.today_purchased = 0
        if world.day % 2 == 0 and carpenter.furniture_stock > 0:
            self.today_purchased = min(carpenter.furniture_stock,2,(self.money)//(carpenter.furniture_price))
            self.money -= (carpenter.furniture_price) * self.today_purchased
            carpenter.money += (carpenter.furniture_price) * self.today_purchased
            self.furniture_stock += self.today_purchased
            carpenter.furniture_stock -= self.today_purchased
            return  self.today_purchased > 0

        else:
            return False


def morning_phase(world,woodcutter,carpenter):#伐木工借车
    world.asked_today = False
    world.returned_today = False
    work_morning = woodcutter.work_morning()
    carpenter.buy_wood(woodcutter)
    return work_morning


def day_time_phase(world,carpenter,merchant,asked):#玩家借车
    world.asked_today = asked
    car_holder = carpenter.car_holder

    if car_holder == "carpenter" and asked:
        cart = carpenter.decide_loan()
        if cart == "lend_cart":
            carpenter.car_holder = "player"
        else:
            carpenter.car_holder = "carpenter"

    furniture_produced = carpenter.make_furniture()
    buy_furniture = merchant.buy_furniture(carpenter,world)

    return furniture_produced,buy_furniture


def evening_phase(world,carpenter,kept):#玩家还车
    if carpenter.car_holder == "player":
        carpenter.return_cart(kept)
        if carpenter.player_action == "return_cart":
            world.returned_today = True
            carpenter.car_holder = "carpenter"
        else:
            carpenter.car_holder = "player"


def end_day_phase(world,carpenter,history):
    if world.returned_today or carpenter.car_holder == "player":
        streak_days = 1  # 今天算第 1 天，再往前数
        today = (world.returned_today, carpenter.car_holder)

        for previous in reversed(history):
            if (previous["returned_today"], previous["car_holder"]) != today:
                break
            streak_days += 1

        carpenter.record_promise(world.returned_today, streak_days)


def step_day(world, carpenter, woodcutter,merchant,asked, kept,history):
    work_morning = morning_phase(world,woodcutter,carpenter)
    furniture_produced,buy_furniture = day_time_phase(world,carpenter,merchant,asked)
    evening_phase(world,carpenter,kept)
    end_day_phase(world,carpenter,history)

    return {
        "day": world.day,
        "asked_today": world.asked_today,
        "returned_today": world.returned_today,
        "trust": carpenter.trust,
        "car_holder": carpenter.car_holder,
        "work_morning": work_morning,
        "worktimes": woodcutter.worktimes,
        "woodcutter_wood_stock": woodcutter.wood_stock,
        "carpenter_furniture_stock": carpenter.furniture_stock,
        "furniture_produced":furniture_produced,
        "buy_furniture": buy_furniture,
        "today_purchased":merchant.today_purchased,
        "merchant_furniture_stock":merchant.furniture_stock,
    }


def ask_yes_no(question):
    while True:
        answer = input(f"{question} [y/n/q]：").strip().lower()
        if answer == "y":
            return True
        if answer == "n":
            return False
        if answer == "q":
            return None
        print("请输入 y、n 或 q。")


if __name__ == "__main__":
    world = World()
    carpenter = Carpenter()
    woodcutter = WoodCutter()
    merchant = Merchant()
    history = []

    while True:
        print(f"\n第{world.day}天开始，持车人={carpenter.car_holder}，"
              f"木匠信任度={carpenter.trust}")

        kept = False
        asked = False
        lend = True

        if carpenter.car_holder == "carpenter":
            asked = ask_yes_no("今天向木匠提出借车请求吗？")
            if asked is None:
                break

        if not carpenter.can_lend() and asked:
            print("信任值过低，无法借车")
            lend = False

        if carpenter.car_holder == "player" or (asked and lend):
            kept = ask_yes_no("今天归还手推车吗？")
            if kept is None:
                break

        record = step_day(world, carpenter,woodcutter,merchant, asked, kept, history)
        history.append(record)

        print(f"第{record.get('day')}天结束,信任度={record.get('trust')}\n"
              f"请求借车={record.get('asked_today')}，实际归还={record.get('returned_today')},"
              f"日终持车人={record.get('car_holder')}\n"
              f"当日是否伐木={record.get('work_morning')}，总伐木次数={record.get('worktimes')},木材储量={record.get('woodcutter_wood_stock')}\n"
              f"当日是否制作家具={record.get('furniture_produced')},家具储量={record.get('carpenter_furniture_stock')}\n"
              f"当日商人是否购买家具={record.get('buy_furniture')},购买家具{record.get('today_purchased')}个,已购买家具{record.get('merchant_furniture_stock')}个\n")
        total_money = carpenter.money + woodcutter.money + merchant.money

        assert total_money == 12, f"金币总量异常，当前总量为{total_money}"
        world.day += 1
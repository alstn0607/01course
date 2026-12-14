import random

import streamlit as st


st.set_page_config(page_title="용사와 힐러", page_icon="⚔️", layout="centered")

PARTY_MAX_HP = {"용사": 100, "힐러": 80}
MONSTER_MAX_HP = {"오크": 70, "슬라임": 55}


def new_game():
    st.session_state.party = {
        "용사": {"hp": PARTY_MAX_HP["용사"], "power": 20},
        "힐러": {"hp": PARTY_MAX_HP["힐러"], "power": 12},
    }
    st.session_state.monsters = [
        {"name": "오크", "hp": MONSTER_MAX_HP["오크"], "power": 12},
        {"name": "슬라임", "hp": MONSTER_MAX_HP["슬라임"], "power": 9},
    ]
    st.session_state.turn = "용사"
    st.session_state.logs = ["전투 시작! 용사의 차례입니다."]
    st.session_state.finished = False
    st.session_state.result = ""


def alive_party():
    return [name for name, member in st.session_state.party.items() if member["hp"] > 0]


def alive_monsters():
    return [monster for monster in st.session_state.monsters if monster["hp"] > 0]


def finish_if_over():
    if not alive_monsters():
        st.session_state.finished = True
        st.session_state.result = "승리"
        st.session_state.logs.append("몬스터를 모두 물리쳤습니다. 승리!")
        return True
    if not alive_party():
        st.session_state.finished = True
        st.session_state.result = "패배"
        st.session_state.logs.append("용사와 힐러가 모두 쓰러졌습니다. 패배했습니다.")
        return True
    return False


def monster_phase():
    if finish_if_over():
        return

    # 각 생존 몬스터가 한 번씩 공격하며, 매 공격마다 생존한 아군 중 대상을 무작위로 고릅니다.
    for monster in alive_monsters():
        targets = alive_party()
        if not targets:
            break
        target_name = random.choice(targets)
        target = st.session_state.party[target_name]
        target["hp"] = max(0, target["hp"] - monster["power"])
        st.session_state.logs.append(
            f"{monster['name']}의 공격! 무작위로 {target_name}을(를) 공격해 체력이 {target['hp']}이 되었습니다."
        )
        if finish_if_over():
            return

    if not st.session_state.finished:
        st.session_state.turn = "용사" if st.session_state.party["용사"]["hp"] > 0 else "힐러"
        st.session_state.logs.append(f"아군 차례입니다. {st.session_state.turn}부터 행동하세요.")


def after_party_action(actor):
    if finish_if_over():
        return
    if actor == "용사" and st.session_state.party["힐러"]["hp"] > 0:
        st.session_state.turn = "힐러"
        st.session_state.logs.append("용사의 행동이 끝났습니다. 힐러의 차례입니다.")
    else:
        monster_phase()


def party_attack(actor, monster_index):
    if st.session_state.finished or st.session_state.turn != actor:
        return
    monster = st.session_state.monsters[monster_index]
    if st.session_state.party[actor]["hp"] <= 0 or monster["hp"] <= 0:
        return
    damage = st.session_state.party[actor]["power"]
    monster["hp"] = max(0, monster["hp"] - damage)
    st.session_state.logs.append(
        f"{actor}의 공격! {monster['name']}에게 {damage} 피해를 주었습니다. 남은 체력: {monster['hp']}"
    )
    after_party_action(actor)


def heal(target_name):
    if st.session_state.finished or st.session_state.turn != "힐러":
        return
    if st.session_state.party["힐러"]["hp"] <= 0 or st.session_state.party[target_name]["hp"] <= 0:
        return
    target = st.session_state.party[target_name]
    before = target["hp"]
    target["hp"] = min(PARTY_MAX_HP[target_name], before + 25)
    st.session_state.logs.append(f"힐러가 {target_name}의 체력을 {before}에서 {target['hp']}로 회복했습니다.")
    after_party_action("힐러")


if "party" not in st.session_state:
    new_game()

st.title("⚔️ 용사와 힐러 vs 몬스터")
st.caption("용사와 힐러가 차례로 행동하면, 살아 있는 몬스터들이 각각 무작위 아군을 공격합니다.")

party_cols = st.columns(2)
for col, (name, member) in zip(party_cols, st.session_state.party.items()):
    with col:
        st.subheader("🧙 " + name if name == "용사" else "💚 " + name)
        st.progress(member["hp"] / PARTY_MAX_HP[name], text=f"체력 {member['hp']} / {PARTY_MAX_HP[name]}")
        if member["hp"] == 0:
            st.caption("쓰러짐")

st.subheader("👾 몬스터")
monster_cols = st.columns(2)
for col, monster in zip(monster_cols, st.session_state.monsters):
    with col:
        maximum = MONSTER_MAX_HP[monster["name"]]
        st.markdown(f"**{monster['name']}** · 공격력 {monster['power']}")
        st.progress(monster["hp"] / maximum, text=f"체력 {monster['hp']} / {maximum}")
        if monster["hp"] == 0:
            st.caption("쓰러짐")

if st.session_state.finished:
    if st.session_state.result == "승리":
        st.success("🎉 승리했습니다!")
    else:
        st.error("💀 패배했습니다.")
else:
    actor = st.session_state.turn
    st.markdown(f"### {actor}의 차례")
    buttons = st.columns(2)
    if actor in ("용사", "힐러"):
        for index, monster in enumerate(st.session_state.monsters):
            st.button(
                f"{actor} → {monster['name']} 공격",
                key=f"{actor}_attack_{index}",
                disabled=monster["hp"] == 0,
                on_click=party_attack,
                args=(actor, index),
                use_container_width=True,
            )
    if actor == "힐러":
        st.markdown("**회복할 아군**")
        heal_cols = st.columns(2)
        for col, target_name in zip(heal_cols, st.session_state.party):
            with col:
                st.button(
                    f"{target_name} 회복 (+25)",
                    key=f"heal_{target_name}",
                    disabled=st.session_state.party[target_name]["hp"] == 0,
                    on_click=heal,
                    args=(target_name,),
                    use_container_width=True,
                )

st.divider()
st.subheader("전투 기록")
for line in reversed(st.session_state.logs):
    st.write(f"• {line}")

if st.button("🔄 새 게임", use_container_width=True):
    new_game()
    st.rerun()

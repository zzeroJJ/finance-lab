# tools — 상태 블록과 클론 가드

두 가지만 있다. 둘 다 "사람이 규칙을 기억한다"를 없애기 위한 것이다.

## state.py

    python3 tools/state.py          # 전체
    python3 tools/state.py --fast   # 해시 검사 생략

원격 fetch부터 하고 HEAD·origin·앞뒤 차이·작업 트리·매니페스트 검사·해시 검사를
한 블록으로 찍는다. 상태를 말할 때는 이 출력을 그대로 인용하고, 첫 줄 시각과
HEAD를 함께 적는다. 이게 없으면 봇마다 다른 시점을 보고 서로 틀렸다고 말한다.

## lab-init.sh / hooks/commit-msg

    sh tools/lab-init.sh finance-lab-manager

클론 뿌리에 `.bot-name`(로컬 파일, 커밋 안 됨)을 쓰고 `core.hooksPath`를
`tools/hooks`로 켠다. 그 뒤로는 이 클론에서 주인 이름과 다른 접두사를 단 커밋이
거부된다. 남의 클론에서 커밋하는 사고를 사람이 아니라 훅이 막는다.

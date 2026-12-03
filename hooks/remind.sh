#!/bin/sh
# thinking-methods：使用者送出訊息時，訊息裡出現特定說法才注入一行提醒，提醒 AI 檢查要不要用這個外掛的 skill。
# 沒出現就什麼都不輸出。關鍵字在同資料夾的 kw-think.txt、kw-speak.txt、kw-do.txt，一行一個（含 JSON 跳脫寫法）。
dir=$(dirname "$0")
input=$(cat)
# 使用者不想要提醒：在 ~/.thinking-methods/ 放一個 no-remind 檔就停
[ -f "$HOME/.thinking-methods/no-remind" ] && exit 0
[ -f "${CLAUDE_PROJECT_DIR:-.}/.thinking-methods-off" ] && exit 0
case "$input" in
  *'"prompt":"/'*|*'"prompt": "/'*) exit 0 ;;
  *'Subagent hand-back'*|*'<agent-message'*|*'<task-notification'*) exit 0 ;;
esac
hit() { printf '%s' "$input" | LC_ALL=C grep -q -i -F -f "$dir/kw-$1.txt"; }
if hit think; then
  echo '（thinking-methods 提醒）這則訊息像是在問推薦、怎麼選、找原因或找資料。如果是，先用 Skill 工具呼叫 thinking-methods:think 再回答；只是閒聊，或下載、安裝、部署這類純執行的事，就不用。'
fi
if hit speak; then
  echo '（thinking-methods 提醒）這則訊息像是要把話講給別人聽（回訊息、寫講稿、說服、談判）。如果是，先呼叫 thinking-methods:speak。'
fi
if hit do; then
  echo '（thinking-methods 提醒）這則訊息提到目標、期限或計畫。要排計畫、問今天做什麼或做到哪了，先呼叫 thinking-methods:do；只是順口提到有期限、要好幾週的目標，就在回答最後提議一次要不要排成計畫，拒絕過就不再提。'
fi
exit 0

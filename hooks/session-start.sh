#!/bin/sh
# thinking-methods：每段對話開始時（含接續、清空、壓縮後），注入分類表與核心規範（session-rules.md），
# 再帶入使用者確認過的習慣（~/.thinking-methods/me.md），以及每週回顧到期的提醒（開了 learn-on 才有）。
# 關掉：在 ~/.thinking-methods/ 放 no-remind 檔（全部關），或在專案資料夾放 .thinking-methods-off（只關這個專案）。
dir=$(dirname "$0")
cat > /dev/null
tm="$HOME/.thinking-methods"
[ -f "$tm/no-remind" ] && exit 0
[ -f "${CLAUDE_PROJECT_DIR:-.}/.thinking-methods-off" ] && exit 0
root=$(cd "$dir/.." && (pwd -W 2>/dev/null || pwd))
sed "s#{{ROOT}}#$root#g" "$dir/session-rules.md"

if [ -s "$tm/me.md" ]; then
  printf '\n## 這個人確認過的習慣（~/.thinking-methods/me.md）\n\n'
  head -n 40 "$tm/me.md"
fi

if [ -f "$tm/learn-on" ]; then
  due=0
  if [ ! -f "$tm/last-review" ]; then
    due=1
  elif [ -x /usr/bin/find ] && [ -n "$(/usr/bin/find "$tm/last-review" -mtime +6 2>/dev/null)" ]; then
    due=1
  fi
  if [ "$due" = 1 ]; then
    printf '\n## 每週回顧到期\n\n上次：%s。照 `%s/skills/think/learn.md` 第二節：先照常回答，在這段對話第一個回答的最後提議一次回顧，提議完就更新 last-review。\n' \
      "$(head -n 1 "$tm/last-review" 2>/dev/null || echo 還沒回顧過)" "$root"
  fi
fi
exit 0

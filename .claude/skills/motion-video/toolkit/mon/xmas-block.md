# Christmas-week block (check-in instructions)
S=/tmp/claude-0/s/139452430146/scratchpad
If $S/rec is missing (container was replaced): mkdir -p $S/rec && cp -r /home/user/Motion/.claude/skills/motion-video/toolkit/. $S/rec/
DUR = min(7140, seconds from now until END) where END is 9:00 AM or 6:00 PM ET:
  python3 -c "from datetime import datetime as D;from zoneinfo import ZoneInfo as Z;n=D.now(Z('America/New_York'));e=n.replace(hour=H,minute=0,second=0);print(int(min(7140,(e-n).total_seconds())))"
Start TWO tracked background jobs (Bash run_in_background, timeout 7200000), from $S/rec:
  python3 mon/record-bos.py $S/xmas/bos DUR
  python3 ne/rec-traffic.py $S/xmas/traffic DUR
Never setsid/nohup/&. If the check-in fired late, start right away and log the gap in $S/xmas/gaps.log.
When both finish: check poll and row counts per hour folder and errors.log, then save the block:
  bash /home/user/Motion/.claude/skills/motion-video/toolkit/mon/save-block.sh $S/xmas rec/bos-xmas
  (orphan branch, one .tar.gz commit per hour, like rec/dc-1118; safe to re-run; a block is only safe once it prints "pushed")

#!/usr/bin/env bash
# summarize-log.sh: quick scan for buildozer / p4a errors and stack traces
if [ -z "$1" ]; then
  echo "Usage: $0 <logfile>"
  exit 2
fi
LOG=$1
echo "Summary for $LOG"
echo "========================"
echo "Last 200 lines:"; tail -n 200 "$LOG"
echo
echo "-- Grep for obvious error keywords --"
grep -nEH "Traceback|ERROR|Exception|ModuleNotFoundError|failed|segfault|undefined reference" "$LOG" | sed -n '1,200p' || echo "(no keywords found)"

echo
echo "-- Show Python traceback blocks --"
# Extract multiline python tracebacks (start with Traceback, grab subsequent indented lines)
awk '/Traceback/ {print; in_trace=1; next} in_trace && /^\s+/ {print; next} in_trace {in_trace=0} ' "$LOG" | sed -n '1,200p' || true

echo
echo "-- End of summary --"

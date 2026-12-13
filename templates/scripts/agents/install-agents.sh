#!/usr/bin/env bash
# templates/scripts/agents/install-agents.sh
#
# Install/uninstall scheduled agents into macOS launchd.
#
# Auto-discovers agent scripts in scripts/agents/*.sh and generates
# launchd plists for each one. Schedule is read from a comment in
# each script:
#
#   # SCHEDULE: daily 03:00
#   # SCHEDULE: weekly monday 06:30
#
# Scripts without a SCHEDULE comment are skipped.
#
# Usage:
#   bash scripts/agents/install-agents.sh             # Install all agents
#   bash scripts/agents/install-agents.sh --unload     # Unload and remove all
#   bash scripts/agents/install-agents.sh --status     # Show agent status
#   bash scripts/agents/install-agents.sh --list       # List discoverable agents
#
# Prerequisites:
#   - macOS with launchd
#   - Claude CLI installed (claude setup-token for non-interactive auth)
#   - Agent scripts in scripts/agents/*.sh with SCHEDULE comments

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
PROJECT_NAME="$(basename "${PROJECT_DIR}")"

# Plist label prefix — all agents for this project share it
LABEL_PREFIX="com.${PROJECT_NAME}"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

# Parse "# SCHEDULE: daily 03:00" or "# SCHEDULE: weekly monday 06:30"
# Returns: type hour minute [weekday]
parse_schedule() {
  local script="$1"
  local schedule_line status day_name time_str weekday
  schedule_line=$(grep '^# SCHEDULE:' "$script") || {
    status=$?
    [ "$status" -eq 1 ] && return 1
    return 2
  }
  local pattern='^# schedule: (daily|weekly ([a-z]+)) ([01]?[0-9]|2[0-3]):([0-5][0-9])$'
  schedule_line=$(printf '%s' "$schedule_line" | tr '[:upper:]' '[:lower:]') || return 2
  [[ $schedule_line =~ $pattern ]] || return 2
  day_name=${BASH_REMATCH[2]}
  time_str="$((10#${BASH_REMATCH[3]})) $((10#${BASH_REMATCH[4]}))"
  case "${BASH_REMATCH[1]}" in
    daily) echo "daily $time_str" ;;
    *)
      case "$day_name" in
        sunday|sun)    weekday=0 ;;
        monday|mon)    weekday=1 ;;
        tuesday|tue)   weekday=2 ;;
        wednesday|wed) weekday=3 ;;
        thursday|thu)  weekday=4 ;;
        friday|fri)    weekday=5 ;;
        saturday|sat)  weekday=6 ;;
        *) return 2 ;;
      esac
      echo "weekly $time_str $weekday"
      ;;
  esac
}

# Generate a launchd plist for an agent script
xml_text() {
  printf '%s' "$1" | sed -e 's/\&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g'
}

generate_plist() {
  local script_path="$1"
  local agent_name="$2"
  local label="${LABEL_PREFIX}.${agent_name}"
  local quoted_script
  printf -v quoted_script '%q' "$script_path"
  local schedule="$3"

  local type hour minute weekday
  type=${schedule%% *}
  schedule=${schedule#* }
  hour=${schedule%% *}
  schedule=${schedule#* }
  minute=${schedule%% *}
  weekday=${schedule#* }

  local calendar_interval
  if [ "$type" = "weekly" ] && [ -n "$weekday" ]; then
    calendar_interval="    <key>Weekday</key>
    <integer>${weekday}</integer>
    <key>Hour</key>
    <integer>${hour}</integer>
    <key>Minute</key>
    <integer>${minute}</integer>"
  else
    calendar_interval="    <key>Hour</key>
    <integer>${hour}</integer>
    <key>Minute</key>
    <integer>${minute}</integer>"
  fi

  # Built in a variable and printed: a here-document is a temporary file under bash 3.2, and where no temporary
  # directory is writable it would fail and leave an empty plist.
  local plist
  plist="<?xml version=\"1.0\" encoding=\"UTF-8\"?>
<!DOCTYPE plist PUBLIC \"-//Apple//DTD PLIST 1.0//EN\" \"http://www.apple.com/DTDs/PropertyList-1.0.dtd\">
<plist version=\"1.0\">
<dict>
  <key>Label</key>
  <string>$(xml_text "$label")</string>

  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>-c</string>
    <string>$(xml_text "exec /bin/bash $quoted_script")</string>
  </array>

  <key>StartCalendarInterval</key>
  <dict>
${calendar_interval}
  </dict>

  <key>StandardOutPath</key>
  <string>$(xml_text "${SYSTEM_LOGS_DIR}/${agent_name}.log")</string>

  <key>StandardErrorPath</key>
  <string>$(xml_text "${SYSTEM_LOGS_DIR}/${agent_name}.error.log")</string>

  <key>HardResourceLimits</key>
  <dict>
    <key>NumberOfFiles</key>
    <integer>122880</integer>
  </dict>

  <key>SoftResourceLimits</key>
  <dict>
    <key>NumberOfFiles</key>
    <integer>122880</integer>
  </dict>

  <key>EnvironmentVariables</key>
  <dict>
    <key>HOME</key>
    <string>$(xml_text "$HOME")</string>
    <key>TERM</key>
    <string>xterm-256color</string>
    <key>PATH</key>
    <string>$(xml_text "/opt/homebrew/bin:/usr/local/bin:${HOME}/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin")</string>
  </dict>
</dict>
</plist>"
  printf '%s\n' "$plist"
}

# Discover all agent scripts with SCHEDULE comments
discover_agents() {
  local script name parsed
  if [ ! -r "$SCRIPT_DIR" ] || [ ! -x "$SCRIPT_DIR" ]; then
    echo "UNKNOWN: cannot read $SCRIPT_DIR" >&2
    return 1
  fi
  for script in "$SCRIPT_DIR"/*.sh; do
    name=${script##*/}
    [ "$name" != install-agents.sh ] || continue
    if [[ -f $script && $name != *'|'* && $name != *$'\n'* ]]; then
      if parsed=$(parse_schedule "$script"); then
        printf '%s|%s\n' "${name%.sh}" "$parsed"
        continue
      elif [ "$?" -eq 1 ]; then
        continue
      fi
    fi
    echo "UNKNOWN: cannot read script or invalid schedule in $script" >&2
    return 1
  done
}

# Collect all rows before making changes. Failure must stop the caller.
read_agents() {
  DISCOVERED=$(discover_agents) || return 1
  if [ -z "$DISCOVERED" ]; then
    echo "  No agent scripts with SCHEDULE comments found."
  fi
}

next_agent() {
  case $DISCOVERED in
    *$'\n'*) AGENT_ROW=${DISCOVERED%%$'\n'*}; DISCOVERED=${DISCOVERED#*$'\n'} ;;
    *) AGENT_ROW=$DISCOVERED; DISCOVERED='' ;;
  esac
  agent_name=${AGENT_ROW%%|*}
  schedule=${AGENT_ROW#*|}
  script_path="$SCRIPT_DIR/$agent_name.sh"
}


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------

setup_mutation_paths() {
  if [[ ${HOME:-} != /* ]]; then
    echo 'BLOCKED / WHY: scheduler installation requires an absolute HOME / FIX: use the owner-supported scheduler environment' >&2
    return 1
  fi
  LAUNCH_AGENTS_DIR="${HOME}/Library/LaunchAgents"
  SYSTEM_LOGS_DIR="${HOME}/Library/Logs/${PROJECT_NAME}"
}

cmd_install() {
  setup_mutation_paths
  echo "Installing ${PROJECT_NAME} scheduled agents..."
  echo "Project: ${PROJECT_DIR}"
  echo ""

  read_agents
  [ -n "$DISCOVERED" ] || return 0
  mkdir -p "${LAUNCH_AGENTS_DIR}"
  mkdir -p "${SYSTEM_LOGS_DIR}"
  mkdir -p "${PROJECT_DIR}/logs"
  mkdir -p "${PROJECT_DIR}/docs/agents"

  local count=0
  while [ -n "$DISCOVERED" ]; do
    next_agent
    [ -n "$AGENT_ROW" ] || continue
    local label="${LABEL_PREFIX}.${agent_name}"
    local target="${LAUNCH_AGENTS_DIR}/${label}.plist"

    # Unload if already loaded
    if [ -f "${target}" ]; then
      unload_if_loaded "$label"
    fi

    # Generate and install plist
    generate_plist "${script_path}" "${agent_name}" "$schedule" > "${target}"
    launchctl bootstrap "gui/$(id -u)" "${target}"
    echo "  Installed ${agent_name} (${schedule})"
    count=$((count + 1))
  done

  echo ""
  echo "${count} agent(s) installed. Verify with:"
  echo "  launchctl list | grep ${LABEL_PREFIX}"
  echo ""
  echo "To trigger an agent manually:"
  echo "  launchctl start ${LABEL_PREFIX}.<agent-name>"
  echo ""
  echo "To uninstall all:"
  local quoted_installer
  printf -v quoted_installer '%q' "${SCRIPT_DIR}/install-agents.sh"
  echo "  bash ${quoted_installer} --unload"
}

cmd_unload() {
  setup_mutation_paths
  echo "Unloading ${PROJECT_NAME} agents..."

  local count=0
  for plist in "${LAUNCH_AGENTS_DIR}/${LABEL_PREFIX}."*.plist; do
    [ -f "$plist" ] || continue
    local label
    label=$(basename "$plist" .plist)
    unload_if_loaded "$label"
    rm -f "$plist"
    echo "  Removed ${label}"
    count=$((count + 1))
  done

  if [ "$count" -eq 0 ]; then
    echo "  No agents found for ${PROJECT_NAME}."
  else
    echo "${count} agent(s) removed."
  fi
}

scheduler_inventory() {
  # A successful all-jobs inventory confirms absence. A failed per-label lookup
  # cannot distinguish an unloaded job from an unavailable scheduler. Keep one
  # snapshot for every row and retain signed signal exits (launchctl(1) list).
  local query_status=0
  SCHEDULER_INVENTORY=$(launchctl list 2>&1) || query_status=$?
  if [ "$query_status" -ne 0 ]; then
    printf 'UNKNOWN: scheduler query failed (exit %s)\n%s\n' "$query_status" "$SCHEDULER_INVENTORY" >&2
    return "$query_status"
  fi
  # The validator reads the whole inventory and decides in END: an awk that exits on the first bad row would leave
  # printf writing into a closed pipe, which pipefail reports as a failure of the whole pipeline.
  if ! printf '%s\n' "$SCHEDULER_INVENTORY" | awk '
    NR == 1 { if (NF != 3 || $1 != "PID" || $2 != "Status" || $3 != "Label") bad = 1; next }
    NF != 3 || ($1 != "-" && $1 !~ /^[0-9]+$/) || $2 !~ /^-?[0-9]+$/ { bad = 1 }
    END { if (NR == 0 || bad) exit 1 }
  '; then
    printf 'UNKNOWN: unrecognized scheduler inventory\n%s\n' "$SCHEDULER_INVENTORY" >&2
    return 1
  fi
}

unload_if_loaded() {
  local label="$1"
  scheduler_inventory
  if printf '%s\n' "$SCHEDULER_INVENTORY" | awk -v label="$label" '
    NR > 1 && $3 == label { found=1 }
    END { exit !found }
  '; then
    # Preserve the plist and native diagnostic on failure. A later explicit
    # retry can reconcile it; deleting/replacing it is not proof of unloading.
    launchctl bootout "gui/$(id -u)/${label}"
  fi
}

cmd_status() {
  echo "${PROJECT_NAME} scheduled agents:"
  echo ""
  read_agents
  scheduler_inventory
  printf '%s\n' "$SCHEDULER_INVENTORY" | SCRIPTS="$DISCOVERED" PREFIX="$LABEL_PREFIX." awk '
    NR > 1 { exits[$3]=$2 }
    END {
      prefix=ENVIRON["PREFIX"]
      n=split(ENVIRON["SCRIPTS"], rows, "\n")
      for (i=1; i<=n; i++) {
        if (!rows[i]) continue
        split(rows[i], fields, "[|]")
        label=prefix fields[1]
        status=(label in exits) ? "LOADED (last exit: " exits[label] ")" : "NOT LOADED"
        printf "  %-25s %-20s %s\n", fields[1], fields[2], status
        delete exits[label]
      }
      for (label in exits) if (index(label, prefix)==1)
        printf "  %s LOADED (last exit: %s), no matching scheduled script\n", label, exits[label]
    }'
}

cmd_list() {
  echo "Discoverable agents in ${SCRIPT_DIR}:"
  echo ""
  read_agents
  while [ -n "$DISCOVERED" ]; do
    next_agent
    [ -n "$AGENT_ROW" ] || continue
    printf "  %-25s %s\n" "${agent_name}" "${schedule}"
  done
}

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if [ "$#" -gt 1 ]; then
  echo "Usage: $(basename "$0") [--unload|--status|--list|--help]" >&2
  exit 2
fi

case "${1:-}" in
  --unload|--remove|--uninstall)
    cmd_unload
    ;;
  --status)
    cmd_status
    ;;
  --list)
    cmd_list
    ;;
  --help|-h)
    echo "Usage: $(basename "$0") [--unload|--status|--list|--help]"
    echo ""
    echo "  (no args)   Install/reload all scheduled agents"
    echo "  --unload    Unload and remove all agents"
    echo "  --status    Show agent load status and last exit codes"
    echo "  --list      List discoverable agent scripts"
    echo "  --help      Show this help"
    ;;
  '')
    cmd_install
    ;;
  *)
    echo "Usage: $(basename "$0") [--unload|--status|--list|--help]" >&2
    exit 2
    ;;
esac

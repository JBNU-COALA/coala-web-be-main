# Source after defining the compose command array. Read only service names, never credentials.
maintenance_worker_enabled() {
    local services
    services="$("${compose[@]}" config --services)" || { echo 'Cannot determine maintenance deployment mode' >&2; exit 1; }
    [[ $'\n'"$services"$'\n' == *$'\nmaintenance-worker\n'* ]]
}

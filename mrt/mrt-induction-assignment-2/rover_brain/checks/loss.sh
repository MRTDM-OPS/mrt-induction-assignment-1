#!/bin/bash
# Run via unshare -Urn bash rover_brain/checks/loss.sh, after sourcing the workspace.
set -e
test "$(readlink /proc/self/ns/net)" != "$(readlink /proc/1/ns/net)" || exit 1
ip link set lo up multicast on
export FASTRTPS_DEFAULT_PROFILES_FILE="$(realpath "$(dirname "$0")/udp.xml")"
export FASTDDS_DEFAULT_PROFILES_FILE="$FASTRTPS_DEFAULT_PROFILES_FILE"
export RMW_FASTRTPS_USE_QOS_FROM_XML=1
export ROS_AUTOMATIC_DISCOVERY_RANGE=SUBNET
tc qdisc add dev lo root netem loss 10%
trap 'tc qdisc del dev lo root' EXIT
for qos in RELIABLE BEST_EFFORT; do
    echo "$qos"
    unshare -m bash -c 'mount -t tmpfs tmpfs /dev/shm && exec ros2 run rover_brain counter_sub --ros-args -p policy:="$1"' _ "$qos" & sub=$!
    sleep 1
    ros2 run rover_brain counter_pub --ros-args -p policy:=$qos
    wait "$sub"
    tc -s qdisc show dev lo
done
tc qdisc del dev lo root
trap - EXIT
echo 'Mismatched QoS'
ros2 run rover_brain counter_sub & sub=$!
ros2 run rover_brain counter_pub --ros-args -p policy:=BEST_EFFORT & pub=$!
sleep 3
ros2 topic info /counter -v --no-daemon --spin-time 2
wait "$sub" "$pub"

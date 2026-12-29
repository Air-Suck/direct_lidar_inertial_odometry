# Demand and shutdown regression

Base this change on the ROS 2 feature branch at c8acc37100e349d70a9d8432d656cbce7e5072cd.
Set the node parameter `publish/onDemand` to true and `map/waitUntilMove` to false
for subscriber-driven outputs without the distance debug history. The default
retains eager publication. A connected ROS monitor is also a subscriber.

Source the Humble install environment, isolate the ROS graph and run
`python3 test/test_demand.py`. The test opens two successive odometry readers
and interrupts the node twice. A timeout, missing sample or nonzero exit fails it.

For the integration regression, play a timestamped Livox Avia recording with
synchronized IMU input in a private graph. Keep odometry active. Count path
appends, output cloud transforms and their publish calls inside a test build,
without attaching observers. Start without optional readers, enable both, then
remove them. Each counter must remain unchanged in both idle windows and advance
when enabled. Verify scan alignment advances in all three windows. Stop during
playback, check both the launch log and process group, then repeat at least three
times. This covers optional output work only. Registration and internal submap
maintenance are still necessary for odometry.

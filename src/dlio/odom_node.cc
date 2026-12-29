/***********************************************************
 *                                                         *
 * Copyright (c)                                           *
 *                                                         *
 * The Verifiable & Control-Theoretic Robotics (VECTR) Lab *
 * University of California, Los Angeles                   *
 *                                                         *
 * Authors: Kenny J. Chen, Ryan Nemiroff, Brett T. Lopez   *
 * Contact: {kennyjchen, ryguyn, btlopez}@ucla.edu         *
 *                                                         *
 ***********************************************************/

#include "dlio/odom.h"
#include <csignal>

namespace {
volatile std::sig_atomic_t stop_requested = 0;
void request_stop(int) { stop_requested = 1; }
}  // namespace

int main(int argc, char** argv) {

  // Leave the ROS context alive until callbacks and submap workers have drained.
  std::signal(SIGINT, request_stop);
  std::signal(SIGTERM, request_stop);
  rclcpp::init(argc, argv, rclcpp::InitOptions(), rclcpp::SignalHandlerOptions::None);
  {
    auto node = std::make_shared<dlio::OdomNode>();
    rclcpp::executors::MultiThreadedExecutor executor;
    auto timer = node->create_wall_timer(std::chrono::milliseconds(25), [&] {
      if (stop_requested) {
        node->requestStop();
        executor.cancel();
      }
    });
    executor.add_node(node);
    executor.spin();
    executor.remove_node(node);
  }
  rclcpp::shutdown();
  return 0;
}

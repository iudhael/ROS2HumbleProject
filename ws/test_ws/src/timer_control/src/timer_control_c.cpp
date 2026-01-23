#include "timer_control/timer_control_header_c.hpp"

#include "rclcpp/rclcpp.hpp"
#include <chrono>
#include "geometry_msgs/msg/twist.hpp"
//#include "interfaces/srv/timer_control.srv"
#include "interfaces/srv/timer_control.hpp"

using std::placeholders::_1;
using std::placeholders::_2;


class TimedCommandPublisher : public rclcpp::Node
{
    public:
        TimedCommandPublisher() : Node("timed_command") 
        {
            this->declare_parameter("command_topic", "/cmd_vel");
            this->declare_parameter("default_duration", 5.0);
            this->declare_parameter("default_linear_angular_speed", std::vector<double>{0.5, 0.0});

            command_topic_ = this->get_parameter("command_topic").as_string();
            default_duration_ = this->get_parameter("default_duration").as_double();
            default_linear_angular_speed_ = this->get_parameter("default_linear_angular_speed").as_double_array();
        
            //creation du service 
            noeud_service = this->create_service<interfaces::srv::TimerControl>("command_service", std::bind(&TimedCommandPublisher::command_callback, this, _1, _2));
            // creation du publisher
            cmd_publisher = this->create_publisher<geometry_msgs::msg::Twist>(command_topic_ , 10);

            is_active = false; //empeche l'envoie d'autre requette  
            RCLCPP_INFO(this->get_logger(), "TimedCommandPublisher ready. Call '/command_service' to start a command.");
        }

    private:
        void command_callback(
            std::shared_ptr<interfaces::srv::TimerControl::Request> request,
            std::shared_ptr<interfaces::srv::TimerControl::Response> response
            )
        {
            if (is_active)
            {
                response->success = false;
                response->reponse = "A command is already active.";
                RCLCPP_INFO(this->get_logger(), "Cannot start a new command. One is already active.");
                
            }
            // si la durre n'a pas été spécifiée on prend la valeur par defaut
            double  duree = (request->t > 0) ? request->t : default_duration_;

            double  linear_speed = (!request->cmd_data.empty()  && request->cmd_data[0] != 0) ?  request->cmd_data[0]   : default_linear_angular_speed_[0];
            double  angular_speed = (!request->cmd_data.empty() && request->cmd_data[1] != 0) ? request->cmd_data[1]  : default_linear_angular_speed_[1];

            this->CommandPublisher(duree, linear_speed, angular_speed );
            response->success = true;
            response->reponse = "Command executed successfully.";


        }

        void CommandPublisher(double  tps, double  cmd1, double  cmd2)
        {
            //temps de debut de la commande + le temps pendant lequel la commande doit s'executer comparer au temps actuel
            auto start_time = this->get_clock()->now(); //permet d'avoir le temps actuel de ROS2
            rclcpp::Duration duration_in_seconds(tps, 0);  

            geometry_msgs::msg::Twist message;
            message.linear.x = cmd1;
            message.angular.z = cmd2;
            RCLCPP_INFO(this->get_logger(), "Publishing command for %.2f seconds.", tps);
            is_active = true;

            while ((start_time + duration_in_seconds) >= this->get_clock()->now())
            {
                cmd_publisher->publish(message);
                // Attendre 0.1 seconde avant de republier
                std::this_thread::sleep_for(std::chrono::milliseconds(100));


            }
            this->stop_command();
        }
        void stop_command()
        {
            geometry_msgs::msg::Twist stop_cmd;
            stop_cmd.linear.x = 0.0;
            stop_cmd.angular.z = 0.0;
            cmd_publisher->publish(stop_cmd);
            RCLCPP_INFO(this->get_logger(), "Command stopped.");
            is_active = false;
        }


        rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_publisher;
        rclcpp::Service<interfaces::srv::TimerControl>::SharedPtr noeud_service;
        
        bool is_active;
        std::string command_topic_;
        double default_duration_;
        std::vector<double> default_linear_angular_speed_;
};

int main(int argc, char **argv) {

    rclcpp::init(argc, argv);
    auto node = std::make_shared<TimedCommandPublisher>();
    rclcpp::spin(node);
    rclcpp::shutdown();

    return 0;
}
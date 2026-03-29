from stable_baselines3.common.env_checker import check_env
from racerenv import RacerEnv

env = RacerEnv()
# It will check your custom environment and output additional warnings if needed
check_env(env)
import argparse
from stable_baselines3 import PPO
from racerenv import RacerEnv

parser = argparse.ArgumentParser()
parser.add_argument("--episodes", type=int, default=None, help="Number of episodes to run (default: infinite)")
parser.add_argument("--map", type=int, default=1, help="Map number to load")
args = parser.parse_args()

models_dir = "models/1672412251"

env = RacerEnv(map_number=args.map)
env.reset()

model_path = f"{models_dir}/720000.zip"
model = PPO.load(model_path, env=env, custom_objects={"observation_space": env.observation_space})

ep = 0
while args.episodes is None or ep < args.episodes:
    obs, _ = env.reset()
    done = False
    while not done:
        action, _states = model.predict(obs)
        obs, rewards, done, truncated, info = env.step(action)
        done = done or truncated
    ep += 1

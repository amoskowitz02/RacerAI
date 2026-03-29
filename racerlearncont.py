import argparse
from stable_baselines3 import PPO
from racerenv import RacerEnv

parser = argparse.ArgumentParser()
parser.add_argument("--map", type=int, default=1, help="Map number to load (0 for random)")
args = parser.parse_args()

models_dir = "models/1672412251"

env = RacerEnv(map_number=args.map)
env.reset()

model_path = f"{models_dir}/720000.zip"
model = PPO.load(model_path, env=env)

TIMESTEPS = 10000
iters = 100
while iters < 125:
    iters += 1
    model.learn(total_timesteps=TIMESTEPS, reset_num_timesteps=False, tb_log_name=f"PPO")
    model.save(f"{models_dir}/{TIMESTEPS*iters}")

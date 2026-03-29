import argparse
from stable_baselines3 import PPO
import os
from racerenv import RacerEnv
import time

parser = argparse.ArgumentParser()
parser.add_argument("--map", type=int, default=1, help="Map number to load (0 for random)")
args = parser.parse_args()

models_dir = f"models/{int(time.time())}/"
logdir = f"logs/{int(time.time())}/"

if not os.path.exists(models_dir):
	os.makedirs(models_dir)

if not os.path.exists(logdir):
	os.makedirs(logdir)

env = RacerEnv(map_number=args.map)
env.reset()

model = PPO('MlpPolicy', env, verbose=1, tensorboard_log=logdir)

TIMESTEPS = 10000
iters = 0
while iters < 10:
	iters += 1
	model.learn(total_timesteps=TIMESTEPS, reset_num_timesteps=False, tb_log_name=f"PPO")
	model.save(f"{models_dir}/{TIMESTEPS*iters}")

from stable_baselines3 import PPO
from racerenv import RacerEnv
from gymnasium import spaces

models_dir = "models/1672412251"

env = RacerEnv()  # continuous: LunarLanderContinuous-v2
env.reset()

model_path = f"{models_dir}/720000.zip"
model = PPO.load(model_path, env=env)

episodes = 5

for ep in range(episodes):
    obs = env.reset()
    done = False
    while not done:
        action, _states = model.predict(obs)
        obs, rewards, done, info = env.step(action)
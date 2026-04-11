import argparse
from stable_baselines3 import PPO
from racerenv import RacerEnv

parser = argparse.ArgumentParser()
parser.add_argument("--episodes", type=int, default=None, help="Number of episodes to run (default: infinite)")
parser.add_argument("--map", type=int, default=1, help="Map number to load (0 for random)")
parser.add_argument("--model", type=str, required=True, help="Path to model zip (e.g. models/1743285600/50000.zip)")
parser.add_argument("--no-probes", action="store_true", help="Hide probe visualizations")
parser.add_argument("--no-hud", action="store_true", help="Hide HUD (score, speed, time, FPS)")
parser.add_argument("--fullscreen", action="store_true", help="Start in fullscreen (toggle with F/F11)")
args = parser.parse_args()

env = RacerEnv(
    map_number=args.map,
    show_probes=not args.no_probes,
    show_hud=not args.no_hud,
    fullscreen=args.fullscreen,
)
env.reset()

model = PPO.load(args.model, env=env, custom_objects={"observation_space": env.observation_space})

ep = 0
while args.episodes is None or ep < args.episodes:
    obs, _ = env.reset()
    done = False
    while not done:
        action, _states = model.predict(obs)
        obs, rewards, done, truncated, info = env.step(action)
        done = done or truncated
    ep += 1

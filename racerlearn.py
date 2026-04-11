import argparse
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
import os
from racerenv import RacerEnv
import time


def make_env(map_number, composite_id=None, render_every=1):
    def _init():
        return RacerEnv(map_number=map_number, composite_id=composite_id, render_every=render_every)
    return _init


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--map", type=int, default=1, help="Map number to load (0 for random)")
    parser.add_argument("--envs", type=int, default=1, help="Number of parallel environments")
    parser.add_argument("--timesteps", type=int, default=None, help="Total timesteps to train (default: infinite, Ctrl+C to stop)")
    parser.add_argument("--save-interval", type=int, default=10000, help="Save checkpoint every N timesteps")
    parser.add_argument("--resume", type=str, default=None, help="Path to model zip to continue training from")
    parser.add_argument("--render-every", type=int, default=1, help="Only render every Nth frame (higher = faster training)")
    args = parser.parse_args()

    ts = int(time.time())
    models_dir = f"models/{ts}/"
    logdir = f"logs/{ts}/"

    os.makedirs(models_dir, exist_ok=True)
    os.makedirs(logdir, exist_ok=True)

    if args.envs > 1:
        RacerEnv.setup_composite(args.envs)
        env = DummyVecEnv([make_env(args.map, composite_id=i, render_every=args.render_every) for i in range(args.envs)])
    else:
        env = RacerEnv(map_number=args.map, render_every=args.render_every)
        env.reset()

    if args.resume:
        model = PPO.load(args.resume, env=env, custom_objects={"observation_space": env.observation_space})
        print(f"Resuming from {args.resume}")
    else:
        model = PPO('MlpPolicy', env, verbose=1, tensorboard_log=logdir)

    print(f"Training with {args.envs} env(s) on map {'random' if args.map == 0 else args.map}")
    print(f"Saving to {models_dir}")
    print(f"Ctrl+C to stop (model auto-saves on exit)")

    steps_done = 0
    try:
        while args.timesteps is None or steps_done < args.timesteps:
            model.learn(total_timesteps=args.save_interval, reset_num_timesteps=False, tb_log_name="PPO")
            steps_done += args.save_interval
            model.save(f"{models_dir}/{steps_done}")
            print(f"Checkpoint: {models_dir}/{steps_done}.zip ({steps_done} steps)")
    except KeyboardInterrupt:
        print(f"\nStopping... saving final model")
        model.save(f"{models_dir}/{steps_done}_final")
        print(f"Saved: {models_dir}/{steps_done}_final.zip")


if __name__ == '__main__':
    main()

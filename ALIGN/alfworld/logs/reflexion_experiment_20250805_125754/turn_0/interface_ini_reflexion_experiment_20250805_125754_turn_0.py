# Turn 0 Interface
def InferRules(init_obs, task):
    return "Mock rules for turn 0"

def WrapStep(env, init_obs, task, agent_action: str, logger):
    obs, reward, done, info = env.step([agent_action])
    obs, reward, done = obs[0], info['won'][0], done[0]
    return obs, reward, done

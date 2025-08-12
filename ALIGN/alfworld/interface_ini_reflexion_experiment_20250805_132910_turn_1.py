def InferRules(init_obs, task):
    rules = """Environment Rules:
1. Visibility: All objects mentioned in the initial observation are visible and interactable.
2. Examination: Only certain objects can be examined (e.g., containers, devices). Others will return "Cannot examine [object]".
3. Opening: Only containers with opening mechanisms can be opened. Others will return "Cannot open [object]".
4. Non-existent Objects: Attempting to interact with non-existent objects will return "[Object] does not exist".
5. Prerequisites: Some actions require prior steps (e.g., must be near an object to interact with it).
6. Feedback: The environment will provide clear feedback about why an action failed when possible."""
    return rules

def WrapStep(env, init_obs, task, agent_action: str, logger):
    # First execute the action normally
    obs, reward, done, info = env.step([agent_action])
    obs, reward, done = obs[0], info['won'][0], done[0]
    
    # Handle special cases
    action_parts = agent_action.lower().split()
    
    # Case 1: 'look' action - return initial observation to maintain consistency
    if action_parts[0] == 'look':
        logger.debug("Handling 'look' action - returning initial observation")
        return init_obs, reward, done
    
    # Case 2: 'examine' action with invalid target
    elif action_parts[0] == 'examine' and 'nothing' in obs.lower():
        target = ' '.join(action_parts[1:])
        new_obs = f"Cannot examine {target}. It either doesn't exist or isn't examinable."
        logger.debug(f"Invalid examine action: {new_obs}")
        return new_obs, reward, done
    
    # Case 3: 'open' action with invalid target
    elif action_parts[0] == 'open' and 'nothing' in obs.lower():
        target = ' '.join(action_parts[1:])
        new_obs = f"Cannot open {target}. It either doesn't exist or isn't openable."
        logger.debug(f"Invalid open action: {new_obs}")
        return new_obs, reward, done
    
    # Default case: return original observation
    return obs, reward, done
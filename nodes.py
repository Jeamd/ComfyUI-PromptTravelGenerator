import random

class PromptTravelGenerator:
    """
    一个为 ComfyUI 设计的自定义节点，用于生成提示词旅行（prompt travel）的字符串。
    它会根据给定的概率，将一个固定的提示词和一组随机提示词组合起来，
    同时确保第一个和最后一个提示词是固定的，并且不会出现连续两个随机提示词。
    """
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "window_count": ("INT", {"default": 10, "min": 2, "max": 1000, "step": 1, "tooltip": "要生成的总提示词（窗口）数量"}),
                "fixed_prompt": ("STRING", {"multiline": False, "default": "杰作, 最高质量"}),
                "random_prompts": ("STRING", {"multiline": True, "default": "美丽的风景\n未来的城市\n一只猫的肖像"}),
                "random_chance": ("FLOAT", {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.01, "tooltip": "在每个位置插入随机提示词的概率"}),
                "connector": ("STRING", {"multiline": False, "default": " | "}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff, "tooltip": "随机种子，用于确保结果可复现"}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("提示词字符串",)
    FUNCTION = "generate_prompt_string"
    CATEGORY = "utils" # 为了更好的组织，修改了类别

    def generate_prompt_string(self, window_count, fixed_prompt, random_prompts, random_chance, connector, seed):
        # 初始化随机数生成器，以确保结果可复现
        rng = random.Random(seed)

        # 处理窗口数量小于2的边缘情况
        if window_count < 2:
            return (fixed_prompt,)

        # 通过分割多行字符串，准备随机提示词列表
        random_prompt_list = [p.strip() for p in random_prompts.splitlines() if p.strip()]
        
        # 如果没有提供有效的随机提示词或固定提示词，则只重复固定提示词
        if not random_prompt_list or not fixed_prompt.strip():
            return (connector.join([fixed_prompt] * window_count),)

        # 开始构建提示词列表
        result_prompts = []
        
        # 规则1：第一个提示词永远是固定提示词
        result_prompts.append(fixed_prompt)
        
        # 这个标志位确保规则3（没有连续两个随机提示词）
        last_prompt_was_random = False

        # 生成中间的提示词（从第二个到倒数第二个）
        for i in range(1, window_count - 1):
            # 决定是否尝试插入一个随机提示词
            should_insert_random = rng.random() < random_chance

            if should_insert_random and not last_prompt_was_random:
                # 成功！添加一个随机提示词
                result_prompts.append(rng.choice(random_prompt_list))
                last_prompt_was_random = True
            else:
                # 失败或规则限制：添加固定提示词
                result_prompts.append(fixed_prompt)
                last_prompt_was_random = False
        
        # 规则2：最后一个提示词永远是固定提示词
        result_prompts.append(fixed_prompt)

        # 将所有生成的提示词拼接成一个单独的字符串
        final_string = connector.join(result_prompts)
        
        return (final_string,)

# ComfyUI 使用这个字典来映射类名到节点实例
NODE_CLASS_MAPPINGS = {
    "PromptTravelGenerator": PromptTravelGenerator
}

# ComfyUI 使用这个字典来映射类名到节点显示名称
NODE_DISPLAY_NAME_MAPPINGS = {
    "PromptTravelGenerator": "提示词旅行生成器"
}

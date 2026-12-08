# ✏️ Exercise 2: Partial Implementation - Build a Recipe Finder Agent

**Difficulty:** Intermediate ⭐⭐

**Time:** 45-60 minutes

**What You'll Learn:**
- How to work with existing code
- Debugging and fixing bugs
- Extending agent functionality
- Real-world scenarios

---

## 🍳 Project: Recipe Finder Agent

An agent that helps you find recipes based on ingredients and dietary preferences.

**What it can do:**
- Find recipes by ingredient
- Filter by diet type (vegetarian, vegan, gluten-free)
- Show ingredients needed
- Provide cooking time and difficulty
- Suggest similar recipes

---

## 🎯 Your Task

The template has some code already written. Your job:

1. **Complete** incomplete functions
2. **Fix** bugs in existing code (there are intentional bugs!)
3. **Implement** the main agent loop
4. **Test** your implementation

---

## 🔍 What's Already Done

✓ Imports  
✓ Setup (client, model)  
✓ System prompt  
✓ Tool definitions  
✓ Mock data (recipe database)  
✓ Error handler (mostly complete)  

---

## ❌ What You Need to Do

### 1. Complete `execute_tool()` Function

**Current State:** Partially implemented

**Your Tasks:**
- Complete `search_recipes` implementation
- Complete `filter_by_diet` implementation
- **FIX BUG:** `show_recipe` function (line ~XX) has logic error
- Complete `get_similar_recipes` implementation

**Bug to Fix:**
The `show_recipe` function tries to access a dict key that doesn't exist. Find and fix it!

**Hint:** Look for `recipes[recipe_id]` - is `recipe_id` being handled correctly?

### 2. Complete Error Handler

**Current State:** Mostly complete, but missing try-except for one error type

**Your Task:**
- Add TimeoutError handling (similar to ValueError)
- Use error category: `"transient"` with `isRetryable: true`

### 3. Implement the Agentic Loop

**Current State:** Completely missing

**Your Task:**
Implement the main loop in `run_recipe_finder()` function:

```python
def run_recipe_finder(user_message: str) -> str:
    # TODO: 
    # 1. Initialize messages list
    # 2. Set MAX_ITERATIONS to 50
    # 3. Create while loop
    # 4. Call client.messages.create()
    # 5. Check stop_reason == "end_turn" (return text)
    # 6. Check stop_reason == "tool_use" (handle tools)
    # 7. Add messages to history
    # Return error if MAX_ITERATIONS reached
```

**Reference:** Look at Exercise 1 solution for the pattern!

---

## 🧪 Testing Your Code

### Run your agent:
```bash
python exercise_2_template.py
```

### Test cases to try:
```
1. "Find me a recipe with chicken"
2. "Show me vegetarian recipes"
3. "What's a good recipe for beginners?"
4. "Show me recipe 1"
5. "Find recipes similar to 1"
```

---

## 🐛 Bugs to Find (There are 2!)

**Bug #1 Location:** `show_recipe` function
**Hint:** Check dictionary access
**What to look for:** KeyError or logic error

**Bug #2 Location:** Loop implementation area
**Hint:** Are messages being updated correctly?
**What to look for:** Infinite loops or wrong message format

---

## ✅ Success Criteria

Your agent is working if:

✓ Finds recipes by ingredient  
✓ Filters by diet type  
✓ Shows specific recipe details  
✓ Finds similar recipes  
✓ Handles errors gracefully  
✓ Doesn't loop infinitely  
✓ No unhandled exceptions  
✓ Bugs are fixed  

---

## 📝 Tips for Success

1. **Don't rewrite everything**
   - Only change what's incomplete
   - Preserve existing code structure

2. **Look for patterns**
   - Exercise 1 solution shows the loop pattern
   - Use it as reference

3. **Test incrementally**
   - Test each tool individually first
   - Then test the full loop

4. **Print debugging info**
   ```python
   print(f"DEBUG: recipe_id = {recipe_id}")
   print(f"DEBUG: Available recipes: {list(recipes.keys())}")
   ```

5. **If stuck on the loop**
   - Copy the loop from Exercise 1
   - Adapt it for your agent

---

## 📚 Reference

- Learning Guide: `../LEARNING_GUIDE.md`
- Exercise 1 Solution: `solutions/exercise_1_solution.py` ← Use as reference!
- Example Agent: `../math_tutor_agent.py`

---

## 🚦 Common Mistakes

### "AttributeError: 'dict' object has no attribute 'get'"
**Fix:** Recipes are stored as dicts, not objects. Use `recipes[id]` not `recipes.id`

### "KeyError: 1"
**Fix:** Check if recipe ID exists before accessing it
```python
if recipe_id not in recipes:
    raise ValueError(f"Recipe {recipe_id} not found")
```

### Agent loops forever
**Fix:** Make sure you're checking `stop_reason` correctly
```python
if response.stop_reason == "end_turn":
    return text  # Don't forget return!
```

### Tool never gets called
**Fix:** Check tool description is clear
**Fix:** Test with explicit request like "Find chicken recipes"

---

## 🏆 Completion Checklist

- [ ] Read all instructions
- [ ] Opened `exercise_2_template.py`
- [ ] Completed `search_recipes` function
- [ ] Completed `filter_by_diet` function
- [ ] Fixed bug in `show_recipe`
- [ ] Completed `get_similar_recipes`
- [ ] Added TimeoutError handling
- [ ] Implemented agentic loop
- [ ] Tested with all 5 test cases
- [ ] Compared with solution file
- [ ] Understood what you did differently

---

**Ready? Open `exercise_2_template.py` and start coding!** 🍳


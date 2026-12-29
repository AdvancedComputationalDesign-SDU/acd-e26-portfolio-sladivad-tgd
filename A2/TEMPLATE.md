# Assignment 2: Fractal Generation Documentation

> Use this as the structure for your write-up. While developing, document here; **before submitting, copy the completed content into `README.md`, replacing its current contents.** Remove unused prompts/placeholders and embed all four result images with captions.

## Table of Contents

- [Pseudo-Code](#pseudo-code)
- [Technical Explanation](#technical-explanation)
- [Geometric Influences](#geometric-influences)
- [Appearance Mapping](#appearance-mapping)
- [Experiments](#experiments)
- [Challenges and Solutions](#challenges-and-solutions)
- [Development Record](#development-record)
- [AI Assistance Record](#ai-assistance-record)
- [References](#references)

---

## Pseudo-Code

### Algorithm Specification
the intention behind the code was to create 2 different cases one in which i found it interesting to take the attractor part and shape it slightly different to also make the length depend on the atractors this makes lines pointed at the attractor point smaller then normal this is also done by implimenting an absolute value component. the other part was to try to get arround self intersection done by using the intersection logic showed in one of the examples in week 6 this is done promarily by creating an adittional variable "existing_lines" that keeps track of the lines in the previous itteration and only ads non intersecting lines to it in the next iteration. additionally some randomness was introduced to both the angle and length of segments.

def growth_rule(start_point, angle, length, target, strength)
this is what gives the growth rule of the atractor point as talked about up above. start point is set to (0,0), angle is their original angle +-45 or +-15 length is the length of the segment and strength is how strongly the atractor works.
the location of the startpoint is first calculated then the angle towards the attractor is found, then this angle is used to modify the original angle and length of the elements.

def growth_rule_1(angle, length, angle_change, length_change, rng)
this is the rng element that creates a slight length and angle offset based on the rng seed 17.
output is an angle + offset and a multiplier on the length

def endpoint(start_point, angle, length):
is the endpoint loop it takes in the start points and angles + lengths and creates the endpoint for line creation

def generate_fractal(start_point, angle, length, depth, params, rng, scene, existing_lines, branch_factor=0.8, angle_rule=20.0, length_rule=0.2)
this is the main unit it checks the length and depth at each step. then one of these fails it stops and if not a for loop is startad that modulates the length and angle of the nex telements in proportion to what the result is in each of the called growth rules.

def draw_result(ax, records, scene)
draws each step with a gradient from brown to orange and a thickness based on depth.

def save_png_pil(png_path, records, scene, size=1080, padding=60):
this is an ai directed workaround as my matplotlib ceeps not letting me create the pictures this is also stated in the coments in the code

def main()
has most definisions in the dictionary as well as printout



---

## Technical Explanation

The process stops in my code if the segments gets to short or if the depth is more then 5 this is as it otherwhise gets verry hard to see the individual branches additionally if there is an intersection between elements they stop at that point and are culled as the other branches continue
---

## Geometric Influences

first influence is an atractor point placed in 50,100 that takes input directions and lengths and rotates/scales them in proportion to the angle difference between the original angle and the angle from base to the atractor.

the second influence works by seeing intersections between each branch with other branches exccept on the starting point as this would have resulted in all of them being culled. then culling the intersecting ones.



## Appearance Mapping

color is chosen from brown to orange based on depth on a continuous scale in addition the attractor is shown as teel when it is active

---

## Experiments
these are the 4 experiments with and without atractor and self intersection
[False False](images/starter_tree.png)
[True False ](images/starter_tree1.png)
[False True](images/starter_tree2.png)
[True True](images/starter_tree3.png)

---

## Challenges and Solutions

One chalange was that i couldent get the x and y fetch to work this i found out was due to it being treeted as a different type a point in stead of a tople 

another was figuring out how to use the dictionary wich took some trial and error ass well as some going on stack overflow

another would be the base point collission in self intersection part wich was worked around with

---

## Development Record

Every student completes this compact record; reuse your experiment figures and checks.

- **Intention and prediction:** What recursive and spatial relationship did you investigate, and what did you expect? Credit your starting approach and identify your own baseline/rule decisions.
- **Meaningful revision:** Show a before/after rule, excerpt, diff, or commit and explain the decision and effect.
- **Checks:** Trace a small recursive case, check each spatial query at a known location/boundary, and repeat a seeded run. State expectations, observations and conclusions.
- **Study conclusion:** What did baseline / A only / B only / A + B reveal about each influence and their combination, and which settings did you select?
- **Learning and limitations:** What do you understand better, and what remains uncertain about your recursive and spatial rules?

---

## AI Assistance Record

Ai was used to debug if i was unable to find anything helpfull on stack overflow and for the print picture part as the original did not work even after a lot of trying

### Tools and Scope

Stack overflow for inspiration and advice and debugging
Google ai for final debugging
classes 6 and its examples for a baseline understanding

### Selected Interactions

>> 
promt Windows fatal exception: code 0xc06d007f
Found the exact culprit! Look at the crash report:
text
Windows fatal exception: code 0xc06d007f
  File "...\matplotlib\backends\backend_qtagg.py", line 75 in print_figure
  File "...\matplotlib\figure.py", line 3395 in savefig
  File "...\fractal_generator.py", line 157 in main
Use code with caution.
Windows fatal exception: code 0xc06d007f inside backend_qtagg.py is a broken Qt DLL in your acd Conda environment—specifically, import fractal_generator loaded matplotlib.pyplot before matplotlib.use('Agg') could switch away from qtagg, so fig.savefig() crashed at the C level inside backend_qtagg!

search result on stack overflow for differences in points additionally how placement in and outside of recursive loops affect outcomes
gave debugging and advice on how to proceed
---

## References


**stack overflow**:[https://stackoverflow.com/questions/24719368/syntaxerror-non-default-argument-follows-default-argument]
**Shapely Manual**: [https://shapely.readthedocs.io/en/stable/manual.html](https://shapely.readthedocs.io/en/stable/manual.html)
**Matplotlib Pyplot Tutorial**: [https://matplotlib.org/stable/tutorials/introductory/pyplot.html](https://matplotlib.org/stable/tutorials/introductory/pyplot.html)
**google search ai**: [https://www.google.com/search]



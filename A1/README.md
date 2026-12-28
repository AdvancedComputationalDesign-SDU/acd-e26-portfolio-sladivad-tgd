# # Assignment 1: 2 methods for simmilar RGB

## Contents

- [Algorithm and Parameters](#algorithm-and-parameters)
- [Technical Explanation](#technical-explanation)
- [Results](#results)
- [Development Record](#development-record)
- [AI Assistance Record](#ai-assistance-record)
- [References](#references)

## Algorithm and Parameters


Question asked: Could 2 similar rgb outputs come from slightly different input geometries

First step was creating a canvas for the project. this is created using a liear space to create each of the different directions with a canvas size of 512 and a domain of 1. 

the  meshgrid is then created from these linspaces resulting in a 512*512 coordinate system

Center point is used to create circular sinbased shapes using waighted distanses both by using the pythagorian equation modified to use higher orders and using min and max to find the highest and lowest possible values of these higher order equations.
one example could be there the standard formular would be:
(a**2 + b**2)//2

This is modified like this:
approach 1: min(a**2 + b**4 , a**4 + b**2)
            max(a**2 + b**4 , a**4 + b**2)

approach 2: (a**2 + b**4)//2
            (a**4 + b**2)//2

shape is created from these distances, a frequency and a random shift dependant on seed number 17

Fields are created using the shapes for each variation using a waight of 0.5
additional shifted fields are created. one by subtracting the original field from 1 to get the inverse and one with a random shift set mod 1.

Shapes and fields are put together into canvases for RGB in the forms:
shape a, shape b, field
and
field ofset, field mod, field

Finaly these are displayed as subplots

hightmapping uses grayscale field for hight referance

RGB is handeled ranging from 0 to 1

Enviroment used is acd(3.9.10)
Names are generally in snakecase and fairly descriptive of function.

If statements often used as gates to be used then choosing between 2 outcomes. A varable above the statement controls the gate.


## Technical Explanation

First choise of canvas. the size was chosen for the purpose of giving enough detail to be able to accurately compare the resulting subplots, it was experienced that the initial 128 resolution was to low. additionally a rectangular canvas was also looked into breafly.
Domain 1 is neded as the range of numbers over the mesh created are of best benifit when ranging from 0 to 1 as this makes midpoints easy to designate and makes sure they dont shift if the canvas size is changed. The canvas size was chosen so that pixelation would be kept to an acceptable level and comparrison between output plots thus would be more easily compared.
Shapes were chosen as looking into the use of min and max comands was found to be interesting and resulting in a field that for some operations was the same as the manipulated pythagorian equations while in others not. This was found to be as they come from the same root data but was still interesting.
patern observed when connected in field was cloverlike with constructive and destructive interferance moving away from center.
Final result has been chosen to end with the same rgb and hightmapping thus loosing some of the indic´viduality from the differing constructions. Each of the supplots for comparrison is kept however.

## Results

For standard RGB representation It is interesting that inner corners of clovers are perfectly white additionally this chppens with crosovers on some liefs as well this accurs as 2 of the colors are mostly always overlapping resulting in all 3 being at their peeks in the same spots.

For the Shifted RGB green chanel being set mod 1 is mostly always active to a small extend but peaks around edges of overlaps creating a greenshifted hazelike effect.

### Selected Square RGB Image



![Selected RGB composition](images/RGB_figure_1.png)


### Matching Colored Surface

hightmapping based on grayscale composite field hight max set to 0.5


![Surface derived from the same composition](images/Surface_1.png)
![Surface derived from the same composition orientation 2](images/Surface_2.png)


### Three-Value Parameter Study

order in distance equation can be manipulated if set to a non even integer it results in the shape opening up to the left and bottom. additionally higher orders result in more squared and thinner shapes.

![variation order in equation set to 5](images/RGB_figure_3.png)
![variation order in equation set to 6](images/RGB_figure_2.png)
![variation order in equation set to 7](images/RGB_figure_4.png)

## Development Record

Every student completes this record. A compact table or short illustrated narrative is welcome. Use [the worked check in the brief](BRIEF.md#a-small-check-and-a-model-explanation) to judge the level of reasoning.

Investigated relation between higher order distances and where these crosses creating interferance. additionally these were created using 2 different methods.
Before going into the experiment i had an idear that higher orders woud strech the result as generally that happens with circles becomming more rectangular when this happens. though i had little knowlage as to what would happen at uneven numbers of magnitude.

one significant change was deciding not to use inverted graphs instead this gives a significantly different outcome. this result i found to be less pleasing and additionally if a canapy was to be made from it as mentioned in class i was of the oppinion that the current approach would be better.
![inverted](images/inverted_result.png)

Additional changes was made to the size of the canvas as 128 was thought to be too small. noted picture is from when invverted geometry was still used
![128*128](images/128_figure.png)

I now understand better the using of numpy when using arays especially since i also breafly considered another way of creating the clover that invluded more line space while rotating, point creation and stacking as i looked into creating random point before deciding ageinst it, distance and trig functions as well as usage of min max and mod wich took me some time to figure out 1 was in numpy and 2 why you cant use the native python comand for them when using the created mesh.

i also feel like i have understood better the setup and use of the plotting tool matplotlib.pyplot for subplotting.

what i would love to look into further in the future would be inegrating both 2d and 3d plots in one window as well as looking into distance closest point from point clouds some more using numpy as i found it interesting but was not quite able to wrap my hed around it enough to impliment in this submission


## AI Assistance Record

i used no ai for this assignment

### Tools and Scope

no ai tools used

### Selected Interactions

stack overflow used to for understanding min and max by looking at thread of another person having a similar question answered 3 years ago accesed d 05/11/2026

## References

Stack overflow, teaching material and lecture from L4 +L5

## Code download:
[Download my Python definition](pattern_generator.py)

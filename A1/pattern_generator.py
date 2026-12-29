import numpy as np
import matplotlib.pyplot as plt

square_true = 1  # Set to 1 for square canvas, 0 for rectangular canvas. this has been added as i at first thought it was interesting to look at different aspect ratios, but later realized that the assignment breif specified square for canvas thus both are included.
canvas_size = 128
if square_true == 1:
    canvas_size_y = canvas_size  # Square canvas
else:
    canvas_size_y = 288  # Adjust height to maintain a 16:9 aspect ratio

domain_size = 1

x_coords = np.linspace(0, domain_size, canvas_size)
y_coords = np.linspace(0, domain_size, canvas_size_y)

x, y = np.meshgrid(x_coords, y_coords)

seed = 17
rnd = np.random.RandomState(seed)
phase_shift = rnd.uniform(0, 3*np.pi)
rnd_0_to_1 = rnd.uniform(0, 1)
print (rnd_0_to_1)

Correction_on = 1  # Set to 1 to enable correction, 0 to disable. Correction is applied to the y-coordinate to maintain the aspect ratio of the pattern.

if Correction_on == 1:
    correction_factor_1 = canvas_size / canvas_size_y
    correction_factor_2 = canvas_size / canvas_size_y
else:
    correction_factor_1 = 1
    correction_factor_2 = 1

# distanse 1 and 2 are functions showing 2 almost continuous paterns that come together in field_1 to create an interesting fully continuous pattern.
disttance_figure_1 = np.maximum((x - 0.5)**2 - ((y - 0.5)*correction_factor_1)**4 , (x - 0.5)**4 - ((y - 0.5)*correction_factor_1)**2)  # pattern will be depending on largest value
disttance_figure_2 = np.minimum((x - 0.5)**2 - ((y - 0.5)*correction_factor_1)**4 , (x - 0.5)**4 - ((y - 0.5)*correction_factor_1)**2)  # pattern will be depending on smalest value

#if the starting paterns have to be continuous this is seberate input that give the same results. Both versions are included as i found this fascinating.
disttance_figure_3 = (x - 0.5)**2 - ((y - 0.5)*correction_factor_1)**4
disttance_figure_4 = (x - 0.5)**4 - ((y - 0.5)*correction_factor_1)**2



f_same = 1  # set to 1 for same frequency between the two patterns, 0 for different frequencies
frequency_1 = 200
if f_same == 1:
    frequency_2 = frequency_1
else:
    frequency_2 = 20

shape_1 = 0.5 * (1 + np.sin(frequency_1 * disttance_figure_1 + phase_shift))
shape_2 = 0.5 * (1 + np.sin(frequency_2 * disttance_figure_2 + phase_shift))

shape_3 = 0.5 * (1 + np.sin(frequency_1 * disttance_figure_3 + phase_shift))
shape_4 = 0.5 * (1 + np.sin(frequency_2 * disttance_figure_4 + phase_shift))


weight_1_with_2 = 0.5 # weight of shape 1 ageinst shape 2 in final patern
field_1 = weight_1_with_2 * shape_1 + weight_1_with_2 * shape_2
field_1_shift_1 = weight_1_with_2 * (1-shape_1) + weight_1_with_2 * (1-shape_2)
field_1_random_mod1 = weight_1_with_2 * np.mod(rnd_0_to_1 - shape_1, 1) + weight_1_with_2 * np.mod(rnd_0_to_1 - shape_2, 1) #this combination was chosen as the mod1 gives an interesting overlay with the other shifts.

weight_3_with_4 = 0.5 # weight of shape 3 ageinst shape 4 in final patern
field_2 = weight_3_with_4 * shape_3 + weight_3_with_4 * shape_4
field_2_shift_1 = weight_3_with_4 * (1-shape_3) + weight_3_with_4 * (1-shape_4)
field_2_random_mod1 = weight_3_with_4 * np.mod(rnd_0_to_1 - shape_3, 1) + weight_3_with_4 * np.mod(rnd_0_to_1 - shape_4, 1)

canvas_rgb_1 = np.stack([shape_1, shape_2, field_1], axis=-1) # note, when stacked like this differences between the two aproaches can once agein be seen as the colors blend differently.
canvas_rgb_2 = np.stack([shape_3, shape_4, field_2], axis=-1)

canvas_rgb_1_shift = np.stack([field_1_shift_1, field_1_random_mod1, field_1], axis=-1) # here i am looking at how the rgb comes out if we use shifts of the final field as the different color chanels.
canvas_rgb_2_shift = np.stack([field_2_shift_1, field_2_random_mod1, field_2], axis=-1)

show_plot = 0

if show_plot == 0:
    fig, axs = plt.subplots(2, 5, figsize=(10, 5)) #subplot has been used with grid layout to acomidate the different outcomes.
    axs[0, 0].imshow(shape_1, cmap="gray", vmax=1, vmin=0, origin="lower")
    axs[0, 0].set_title("Approach 1 s1")
    axs[0, 0].axis("off")
    axs[0, 1].imshow(shape_2, cmap="gray", vmax=1, vmin=0, origin="lower")
    axs[0, 1].set_title("Approach 1 s2")
    axs[0, 1].axis("off")
    axs[0, 2].imshow(field_1, cmap="gray", vmax=1, vmin=0, origin="lower")
    axs[0, 2].set_title("Combined field")
    axs[0, 2].axis("off")
    axs[0, 3].imshow(canvas_rgb_1, vmax=1, vmin=0, origin="lower")
    axs[0, 3].set_title("RGB reresentation")
    axs[0, 3].axis("off")
    axs[0, 4].imshow(canvas_rgb_1_shift, vmax=1, vmin=0, origin="lower")
    axs[0, 4].set_title("RGB (shifted)")
    axs[0, 4].axis("off")
    axs[1, 0].imshow(shape_3, cmap="gray", vmax=1, vmin=0, origin="lower")
    axs[1, 0].set_title("Approach 2 s1")
    axs[1, 0].axis("off")
    axs[1, 1].imshow(shape_4, cmap="gray", vmax=1, vmin=0, origin="lower")
    axs[1, 1].set_title("Approach 2 s2")
    axs[1, 1].axis("off")
    axs[1, 2].imshow(field_2, cmap="gray", vmax=1, vmin=0, origin="lower")
    axs[1, 2].set_title("Combined field")
    axs[1, 2].axis("off")
    axs[1, 3].imshow(canvas_rgb_2, vmax=1, vmin=0, origin="lower")
    axs[1, 3].set_title("RGB reresentation")
    axs[1, 3].axis("off")
    axs[1, 4].imshow(canvas_rgb_2_shift, vmax=1, vmin=0, origin="lower")
    axs[1, 4].set_title("RGB (shifted)")
    axs[1, 4].axis("off")
    plt.show()
else:
    fig = plt.figure(figsize=(12, 9))
    three_D_1 = fig.add_subplot(111, projection='3d')
    three_D_1.plot_surface(x, y, field_1*0.5, facecolors=canvas_rgb_1_shift)
    three_D_1.set_title("3D representation of Approach 1")
    three_D_1.set_xlabel("X-axis")
    three_D_1.set_ylabel("y-axis")
    three_D_1.set_zlabel("z-axis")
    plt.show()

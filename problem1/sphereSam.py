import numpy as np
import matplotlib.pyplot as plt

"""n independent uniform points on the unit sphere."""
# To distribute points evenly across the sphere, the probability of landing 
# in any horizontal slice must be proportional to that slice's surface area
'''
Sphere’s area element: dA = sinφ dφ dθ

“Uniform on the sphere” means the probability of a region is its area divided 
by the total area 4π. So the joint density of (θ, φ) is
    f(θ, φ) = sinφ / (4π)
It factors into two independent pieces:
    θ ~ Uniform(0, 2π), since the density doesn’t depend on θ.
    φ has density sinφ / 2 on [0, π]. 
        This part needs INVERSE-CDF sampling.
    
    The CDF of φ is:
    F(φ) = ∫₀^φ (sin t / 2) dt = (1 − cos φ) / 2
    Set F(φ) = U with U ~ Uniform(0, 1), and solve:
        cos φ = 1 − 2U ⟹ φ = arccos(1 − 2U)
    Since 1 − 2U is uniform on [−1, 1], the height z = cos φ is uniform on [−1, 1].
'''

'''
Sample Z ~ Uniform(-1, 1) & theta ~ Uniform(0, 2pi)
    Z is the vertical height along the z-axis (from the South Pole at -1)
    to the North Pole at +1), and theta is the azimuthal angle (longitude)
    around the equator.
    NO need to sample phi separately because Z determines phi through the
    trigonometric relationship z = cosφ
'''

def sample_sphere(n, rng):
    # longitude in [0, 2*pi)
    theta = rng.uniform(0, 2 * np.pi, n)
    # z = cos(phi): the vertical height
    z = rng.uniform(-1, 1, n)
    # r = sin(phi): radius of the circle at height z
    r = np.sqrt(1 - z**2)

    x = r * np.cos(theta)
    y = r * np.sin(theta)

    return x, y, z

if __name__ == "__main__":
# Reusable: is true only when run the file directly. 
# When another file imports it, this block is skipped.
    rng = np.random.default_rng(407) # fixed seed
    x, y, z = sample_sphere(1000, rng)

    fig = plt.figure(figsize=(6,6))
    ax = fig.add_subplot(projection="3d")
    ax.scatter(x, y, z, s=4)
    ax.set_box_aspect((1, 1, 1))
    ax.set_title("1000 uniform points on the unit sphere")
    plt.savefig("sphere_1000.png", dpi=200)
    plt.show()

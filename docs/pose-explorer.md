# Vehicle pose explorer

A vehicle's **pose** in the plane is its position $(x, y)$ and heading $\theta$, measured
counterclockwise from the observer's $+x$ axis. The pose defines the homogeneous transform that maps
points from the vehicle frame into the observer frame:

$$
{}^{O}T_{V} = \begin{bmatrix} \cos\theta & -\sin\theta & x \\ \sin\theta & \cos\theta & y \\ 0 & 0 & 1 \end{bmatrix}
$$

!!! tip "How to use"
    In the notebook below, choose **Run → Run All Cells**, then drag the vehicle, drag its yellow
    heading handle, or use the sliders.
    [Open it full screen](../lite/notebooks/index.html?path=vehicle_pose_explorer.ipynb){ target=_blank }
    if the embedded view feels cramped.

<div class="lite-frame">
  <iframe src="../lite/notebooks/index.html?path=vehicle_pose_explorer.ipynb"
          title="Vehicle pose explorer notebook"></iframe>
</div>

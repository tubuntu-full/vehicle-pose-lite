# Vehicle pose explorer

A vehicle's **pose** in the plane is its position $(x, y)$ and heading $\theta$, measured
counterclockwise from the observer's $+x$ axis. The pose defines the homogeneous transform that maps
points from the vehicle frame into the observer frame:

$$
{}^{O}T_{V} = \begin{bmatrix} \cos\theta & -\sin\theta & x \\ \sin\theta & \cos\theta & y \\ 0 & 0 & 1 \end{bmatrix}
$$

The explorer below starts by itself. The first load takes about 30 seconds while Python downloads
into your browser.

!!! tip "How to use"
    Drag the vehicle, drag its yellow heading handle, or use the sliders. You can also type Python in
    the box at the bottom of the explorer: try `explorer.T` or `explorer.set(x=2, theta=90)`.

<div class="lite-frame">
  <iframe src="../lite/repl/index.html?kernel=python&showBanner=0&hideCodeInput=1&code=%25pip%20install%20-q%20ipympl%3D%3D0.10.0%20ipywidgets%0A%25matplotlib%20ipympl%0Afrom%20pose_explorer%20import%20PoseExplorer%0Aexplorer%20%3D%20PoseExplorer%28%29%0Aexplorer"
          title="Vehicle pose explorer"></iframe>
</div>

## Exercises

The full notebook has the explanation, worked examples and exercises:
[open the vehicle pose notebook](../lite/notebooks/index.html?path=vehicle_pose_explorer.ipynb){ target=_blank }.

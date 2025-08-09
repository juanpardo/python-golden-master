from src.golden_master.golden_master import golden_masterfrom src.golden_master.golden_master import GoldenMasterMode

# Golden Master

A Python library that allows you to quickly write golden master tests (also known as approval tests).

The name comes from certain fabrication processes like music vinyls, where a perfect copy
is manufactured first, and where other copies are derived from.

This library helps to ensure the behaviours you want to test are reproducible without
actually having to define them.

For example, given the following function:
```python
def sum_numbers(a, b):
    return a + b
```

Let's quickly write a golden master test for it:
```python
from golden_master import golden_master, GoldenMasterMode, golden_master_result

@golden_master(GoldenMasterMode.CREATE)
def test_sum_numbers():
    result = sum_numbers(1, 2)
    golden_master_result([1, 2], result)
```

If you run this code, the library will automatically generate a file containing the
input and output passed as parameters to the function `golden_master_result`.
The file is a text file and its default name is the concatenation of the name of the 
file where the function and the name of the test function itself.
The file is stored in a folder called `golden_master` in the same folder than the
function file.

The test will fail because at this moment no comparison has been made, but now the test
is ready and the golden master file for the test will ensure that future test runs
yield the same results.

To truly compare the result, the decorator parameter must be removed (or changed to 
`GoldenMasterMode.COMPARE`).
If the test is run a second time, the test will pass.

The `sum_numbers` function can now be safely refactored, for example, and any change in
its behaviour will be catched by the golden master comparison.

Of course, this is a simple example and to truly ensure the behaviour stays the same
the test should be more complex and capture many more use cases.

In order to achieve this, the test could include several calls to `golden_master_result`,
storing multiple results.

There are better ways to increase the coverage, though, the golden master library can 
be used in combination with other libraries like pytest parametrize and hypothesis,
which makes writing complex tests much cleaner and easier.

Here is an example using pytest parametrize:
```python
from golden_master import golden_master, golden_master_result
import pytest

@golden_master
@pytest.mark.parametrize("a, b", [(1, 2), (0, 0), (1, 1), (10, -1)])
def test_sum_numbers(a, b):
    result = sum_numbers(a, b)
    golden_master_result([a, b], result)
```

Here is an example using hypothesis:
```python
from golden_master import golden_master, golden_master_result
from hypothesis import given, strategies as st

@golden_master
@given(a=st.integers(), b=st.integers())
def test_sum_numbers(a, b):
    result = sum_numbers(a, b)
    golden_master_result([a, b], result)
```

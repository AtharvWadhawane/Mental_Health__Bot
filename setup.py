#Setting Up Project as Local Package  , meaning : 

# Local Package in Simple Terms
# Imagine you’re working on a big Python project with multiple files. Instead of copying and pasting code everywhere, you can turn your project into a package so you can import it like any other Python library.

# Instead of copying and pasting notes (code) from one notebook to another, you hand over the whole book (package) so you can access and update it anytime.
# If you make changes in the original book (package), they automatically reflect everywhere it’s used.
# No need to manually copy content every time!

from setuptools import find_packages, setup

setup(
 name= 'Menatl Health Bot GenAi',
 version= '0.0.0', 
 author= 'Atharv Wadhawane',
 author_email= 'atharvwadhawane@gmail.com',
 packages= find_packages(),
 install_requires = []
)
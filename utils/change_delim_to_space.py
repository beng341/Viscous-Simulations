import csv
import os 
import glob

PATH_to_dir = '../data/Larger-Networks/gemsec_facebook_dataset/*.csv'

files = glob.glob(PATH_to_dir)
for file in files :
	reader = csv.reader(open(file, "rU"), delimiter=',')
	output_name = file.rstrip(".csv")
	output_name = output_name + ".txt"
	writer = csv.writer(open(output_name, 'w'), delimiter=' ')
	writer.writerows(reader)



print("Delimiters successfully changed")
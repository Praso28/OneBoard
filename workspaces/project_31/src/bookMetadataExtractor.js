const mongoose = require('mongoose');

// Connect to MongoDB
mongoose.connect('mongodb://localhost/ragDatabase', { useNewUrlParser: true, useUnifiedTopology: true });

// Define a schema for the book metadata document
const bookSchema = new mongoose.Schema({
  author: String,
  publicationDate: Date,
  title: String,
  isbn13: String
});

// Create a collection based on the schema
const Book = mongoose.model('Book', bookSchema);

// Function to extract metadata from a JSON file
function extractMetadata(filePath) {
  const fs = require('fs');
  const fileContent = fs.readFileSync(filePath, 'utf8');
  try {
    const metadata = JSON.parse(fileContent);
    return metadata;
  } catch (err) {
    console.error(`Error parsing metadata in ${filePath}: ${err}`);
    return null;
  }
}

// Function to process a book's metadata and store it in the database
function processBookMetadata(metadata) {
  const { author, publicationDate, title, isbn13 } = metadata;
  if (!author || !publicationDate || !title || !isbn13) {
    console.warn(`Incomplete metadata for ${title}`);
    return;
  }
  const book = new Book({
    author,
    publicationDate: new Date(publicationDate),
    title,
    isbn13
  });
  book.save((err) => {
    if (err) {
      console.error(`Error saving metadata for ${title}: ${err}`);
    } else {
      console.log(`Metadata saved for ${title}`);
    }
  });
}

// Path to the directory containing JSON files with book metadata
const metadataDir = 'metadata/';

// Walk through the directory and extract metadata from each file
require('fs').readdirSync(metadataDir).forEach((file) => {
  const filePath = `${metadataDir}${file}`;
  const metadata = extractMetadata(filePath);
  if (metadata) {
    processBookMetadata(metadata);
  }
});

"""Run only inside an operator-provisioned disposable Linux guest; no host module loading.
Guest setup must have loaded the exact module and established isolation beforehand.
This script never invokes insmod/rmmod itself.
"""
import errno
import os
import unittest

@unittest.skipUnless(os.getenv('KERNELFORGE_GUEST_TEST')=='1','explicit guest execution required')
class Echo(unittest.TestCase):
    def setUp(self):
        self.fd=os.open('/dev/kf_echo',os.O_RDWR);self.addCleanup(os.close,self.fd)
    def test_empty(self):self.assertEqual(os.read(self.fd,10),b'')
    def test_partial_eof(self):
        self.assertEqual(os.write(self.fd,b'hello'),5);self.assertEqual(os.read(self.fd,2),b'he');self.assertEqual(os.read(self.fd,9),b'llo');self.assertEqual(os.read(self.fd,1),b'')
    def test_capacity(self):
        value=bytes(range(256));self.assertEqual(os.write(self.fd,value),256);self.assertEqual(os.read(self.fd,256),value)
    def test_oversize_preserves_state(self):
        os.write(self.fd,b'old')
        with self.assertRaises(OSError) as cm:os.write(self.fd,b'x'*257)
        self.assertEqual(cm.exception.errno,errno.EMSGSIZE);self.assertEqual(os.read(self.fd,3),b'old')
    def test_zero_write(self):
        os.write(self.fd,b'old');self.assertEqual(os.write(self.fd,b''),0);self.assertEqual(os.read(self.fd,3),b'old')
    def test_independent_opens(self):
        other=os.open('/dev/kf_echo',os.O_RDWR);self.addCleanup(os.close,other);os.write(self.fd,b'x');self.assertEqual(os.read(other,1),b'')
    def test_dup_cursor(self):
        other=os.dup(self.fd);self.addCleanup(os.close,other);os.write(self.fd,b'ab');self.assertEqual(os.read(self.fd,1),b'a');self.assertEqual(os.read(other,1),b'b')
    def test_no_seek(self):
        with self.assertRaises(OSError) as cm:os.lseek(self.fd,0,os.SEEK_SET)
        self.assertEqual(cm.exception.errno,errno.ESPIPE)

if __name__=='__main__':unittest.main(verbosity=2)
